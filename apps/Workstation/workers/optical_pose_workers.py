"""Background workers for CPU-heavy optical-pose presentation commands."""

from __future__ import annotations

import threading

from PyQt5 import QtCore

from Workstation.optical_pose.auto_selection import OpticalPoseAutoSelectJob


class OpticalPoseAutoSelectWorker(QtCore.QObject):
    """Run one frozen-frame auto-selection without blocking the Qt GUI thread."""

    completed = QtCore.pyqtSignal(object)
    failed = QtCore.pyqtSignal(str)
    finished = QtCore.pyqtSignal()

    def __init__(self, job: OpticalPoseAutoSelectJob, parent: QtCore.QObject | None = None) -> None:
        super().__init__(parent)
        self.job = job
        self._cancel_requested = False

    @QtCore.pyqtSlot()
    def run(self) -> None:
        try:
            if self._cancel_requested:
                return
            self.completed.emit(self.job.run())
        except Exception as exc:
            self.failed.emit(str(exc))
        finally:
            self.finished.emit()

    @QtCore.pyqtSlot()
    def cancel(self) -> None:
        """Prevent a queued job from starting; running OpenCV work is not interrupted."""

        self._cancel_requested = True


class OpticalPoseSolverBatchWorker(QtCore.QObject):
    """Compute admitted immutable jobs; never register candidates or touch UI."""
    result_ready = QtCore.pyqtSignal(object)
    failed = QtCore.pyqtSignal(str)
    finished = QtCore.pyqtSignal()

    def __init__(self, job, parent=None):
        super().__init__(parent)
        self.job = job
        self.cancel_event = threading.Event()

    @QtCore.pyqtSlot()
    def run(self):
        try:
            self.job.run(self.cancel_event, self.result_ready.emit)
        except Exception as exc:
            self.failed.emit(str(exc))
        finally:
            self.finished.emit()

    def cancel(self):
        # Called directly by the GUI owner while the worker event loop may
        # be occupied in native code. Event.set is explicitly thread-safe.
        self.cancel_event.set()


__all__ = ["OpticalPoseAutoSelectWorker", "OpticalPoseSolverBatchWorker"]
