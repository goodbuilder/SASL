"""Bounded P1/P2 heartbeat discovery. No telemetry values enter the candidate table."""
from __future__ import annotations

from contextlib import ExitStack
from ipaddress import IPv4Address
import select
import socket
import time

from .network import local_ipv4_interfaces
from .pixhawk_link.policy import MAVLINK_GCS_SOURCE_SYSTEM, MAVLINK_GCS_SOURCE_COMPONENT


def relay_address(endpoint: str) -> tuple[str, int] | None:
    if not endpoint.startswith(("udpout:", "wifi:")):
        return None
    try:
        _, host, port = endpoint.split(":")
        address = IPv4Address(host)
        if not (address.is_multicast or address.is_unspecified) and 0 < int(port) < 65536:
            return str(address), int(port)
    except ValueError:
        pass
    return None


def discover_wifi_relays(
    peers: tuple[str, ...], endpoints: tuple[str, ...], busy_ports: tuple[int, ...] = (),
    *, timeout: float = 2.2,
) -> list[dict[str, object]]:
    """Probe reply-to-sender relays, then fixed-port relays on unanswered ports."""
    rows = _probe(peers, endpoints, busy_ports, timeout, fixed=False)
    answered = tuple(int(row["value"].rsplit(":", 1)[1]) for row in rows)
    return rows + _probe(peers, endpoints, (*busy_ports, *answered), timeout, fixed=True)


def _probe(peers, endpoints, busy_ports, timeout, *, fixed):
    """One GCS heartbeat per Wi-Fi broadcast destination and configured on-link peer.

    Replies must reach our temporary socket from the advertised service port.
    Keep separate parsers because serial frames may span datagrams.
    """
    links = [link for link in local_ipv4_interfaces(include_wireless=True)
             if link.name.startswith("wl") and link.address.network.prefixlen <= 30]
    if not links:
        return []
    from pymavlink.dialects.v20 import common as mav

    encoder = mav.MAVLink(None, srcSystem=MAVLINK_GCS_SOURCE_SYSTEM,
                          srcComponent=MAVLINK_GCS_SOURCE_COMPONENT)
    heartbeat = mav.MAVLink_heartbeat_message(
        mav.MAV_TYPE_GCS, mav.MAV_AUTOPILOT_INVALID, 0, 0, mav.MAV_STATE_ACTIVE, 3
    ).pack(encoder)
    targets = {14550: set(), 14551: set()}
    for peer, endpoint in zip(peers, endpoints):
        remote = relay_address(endpoint)
        if remote:
            peer, port = remote
        elif endpoint.startswith("udpin:") and endpoint.rsplit(":", 1)[-1].isdigit():
            port = int(endpoint.rsplit(":", 1)[-1])
        else:
            continue
        if 0 < port < 65536:
            targets.setdefault(port, set()).add(peer)

    rows = []
    parsers = {}
    identities = {}
    with ExitStack() as stack:
        readers = {}
        for link in links:
            local = str(link.address.ip)
            network = link.address.network
            for port, hosts in targets.items():
                if port in busy_ports:
                    continue
                try:
                    sock = stack.enter_context(socket.socket(socket.AF_INET, socket.SOCK_DGRAM))
                    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
                    # Never solicit a relay already owned by another local process.
                    if not fixed:
                        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as check:
                            check.bind((local, port))
                    sock.bind((local, port if fixed else 0))
                    sock.setblocking(False)
                except OSError:
                    continue
                readers[sock] = (link, port)
                destinations = set(hosts)
                if port in (14550, 14551):
                    destinations.add(str(network.broadcast_address))
                for host in destinations:
                    try:
                        if IPv4Address(host) in network and host != local:
                            sock.sendto(heartbeat, (host, port))
                    except (ValueError, OSError):
                        continue
        deadline = time.monotonic() + timeout
        while readers and (remaining := deadline - time.monotonic()) > 0:
            for sock in select.select(list(readers), [], [], remaining)[0]:
                link, port = readers[sock]
                try:
                    data, (host, source_port) = sock.recvfrom(65535)
                except OSError:
                    readers.pop(sock)
                    continue
                if (source_port != port or host == str(link.address.ip)
                        or IPv4Address(host) not in link.address.network):
                    continue
                key = (link.name, host, port)
                if key not in parsers:
                    if len(parsers) >= 64:
                        continue
                    parsers[key] = mav.MAVLink(None)
                    parsers[key].robust_parsing = True
                for msg in parsers[key].parse_buffer(data) or ():
                    if (msg.get_type() == "HEARTBEAT" and msg.get_srcComponent() == 1
                            and msg.autopilot == mav.MAV_AUTOPILOT_PX4 and msg.type != mav.MAV_TYPE_GCS):
                        identities.setdefault(key, set()).add(msg.get_srcSystem())
        for (interface, host, port), ids in sorted(identities.items()):
            if len(ids) != 1 or not ids <= {1, 2}:
                continue
            sysid = next(iter(ids))
            mode = "wifi" if fixed else "udpout"
            rows.append(dict(kind="WIFI", interface=interface, value=f"{host}:{port}",
                             relay_url=f"{mode}:{host}:{port}",
                             system_id=sysid, component_id=1, status="PX4 HEARTBEAT",
                             candidate_id=f"{mode}:{interface}:{host}:{port}:{sysid}"))
    return rows
