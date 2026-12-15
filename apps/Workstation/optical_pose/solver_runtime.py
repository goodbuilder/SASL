"""Own one admitted solver batch and deliver its results on the GUI thread.

The worker sees only a prepared job and a thread-safe cancellation event.
Native calls are allowed to return before retirement; force_stop never kills a
thread inside OpenCV/SciPy. The owner retains all resource handles until exit.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable
from PyQt5 import QtCore
from Workstation.workers.optical_pose_workers import OpticalPoseSolverBatchWorker


@dataclass
class SolverBatchTask:
    token: int
    batch_id: str
    thread: QtCore.QThread
    worker: OpticalPoseSolverBatchWorker
    relay: object = None
    terminal: bool = False


class _SolverBatchRelay(QtCore.QObject):
    def __init__(self, owner, task):
        super().__init__(owner)
        self.owner, self.task = owner, task

    @QtCore.pyqtSlot(object)
    def result(self, result):
        self.owner.deliver(self.task, result=result)

    @QtCore.pyqtSlot(str)
    def failed(self, message):
        self.owner.deliver(self.task, error=message)

    @QtCore.pyqtSlot()
    def finished(self):
        self.owner.retire(self.task)


class OpticalSolverBatchRuntime(QtCore.QObject):
    """One batch, one bounded worker, queued owner-thread commits."""
    def __init__(self, parent=None, *, received: Callable, failed: Callable, retired: Callable):
        super().__init__(parent)
        for name, callback in (("received", received), ("failed", failed), ("retired", retired)):
            if not callable(callback):
                raise TypeError(f"Missing solver batch callback: {name}")
        self._received, self._failed, self._retired = received, failed, retired
        self._task = None
        self._next_token = 0
        self._closing = False
        self.callback_error = ""
        self.worker_thread = None
        self.worker = None

    @property
    def busy(self):
        return self._task is not None

    @property
    def batch_id(self):
        return self._task.batch_id if self._task is not None else ""

    def start(self, job):
        if QtCore.QThread.currentThread() is not self.thread():
            raise RuntimeError("Solver batches must start on the Qt owner thread")
        if self._closing:
            raise RuntimeError("Solver batch runtime is shutting down")
        if self.busy:
            raise RuntimeError("A solver batch is already running")
        if not callable(getattr(job, "run", None)) or not str(getattr(job, "batch_id", "")):
            raise TypeError("Solver batch requires an admitted job with a batch ID")
        worker = OpticalPoseSolverBatchWorker(job)
        thread = QtCore.QThread(self)
        self._next_token += 1
        task = SolverBatchTask(self._next_token, str(job.batch_id), thread, worker)
        relay = _SolverBatchRelay(self, task)
        task.relay = relay
        thread.started.connect(worker.run)
        worker.result_ready.connect(relay.result, QtCore.Qt.QueuedConnection)
        worker.failed.connect(relay.failed, QtCore.Qt.QueuedConnection)
        worker.finished.connect(thread.quit, QtCore.Qt.DirectConnection)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(relay.finished, QtCore.Qt.QueuedConnection)
        thread.finished.connect(thread.deleteLater)
        worker.moveToThread(thread)
        self._task = task
        self.worker_thread, self.worker = thread, worker
        try:
            thread.start()
            if not thread.isRunning() and not thread.isFinished():
                raise RuntimeError("Solver worker thread did not start")
        except Exception:
            if thread.isRunning():
                # A partially successful start still owns live native work.
                # Keep handles and queued callbacks until normal retirement.
                worker.cancel()
            else:
                self._task = None
                self.worker_thread = self.worker = None
                relay.deleteLater()
                worker.deleteLater()
                thread.deleteLater()
            raise
        return task

    def deliver(self, task, *, result=None, error=None):
        if self._task is not task or task.terminal:
            return
        try:
            if error is None:
                self._received(result)
            else:
                self._failed(str(error))
        except Exception as exc:
            self.callback_error = str(exc)
            # A failed owner-thread commit must not let later calculations
            # appear committed. Completed prior runs remain available.
            task.worker.cancel()
            try:
                self._failed(str(exc))
            except Exception as presentation_error:
                self.callback_error += f"; error presentation: {presentation_error}"

    def cancel(self):
        if self._task is not None:
            self._task.worker.cancel()
        return not self.busy

    def request_stop(self):
        self._closing = True
        return self.cancel()

    def force_stop(self, *, wait_ms=500):
        """Cooperatively drain; retain running native work and handles."""
        self.request_stop()
        task = self._task
        if task is None:
            return True
        try:
            if task.thread.isRunning() and not task.thread.wait(max(0, int(wait_ms))):
                return False
        except RuntimeError:
            pass
        # Queued result and retirement callbacks are processed by the owner
        # event loop. Do not discard them merely because the worker exited.
        return not self.busy

    def retire(self, task):
        if self._task is not task:
            return
        task.terminal = True
        self._task = None
        self.worker_thread = self.worker = None
        try:
            self._retired()
        except Exception as exc:
            self.callback_error = str(exc)
        finally:
            task.relay.deleteLater()

    def resource_inventory(self):
        task = self._task
        prefix = f"optical_solver_{id(self)}"
        return {
            f"{prefix}_thread": None if task is None else task.thread,
            f"{prefix}_worker": None if task is None else task.worker,
        }
