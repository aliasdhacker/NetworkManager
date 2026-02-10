import re
import socket
import subprocess
import concurrent.futures
import ipaddress
from dataclasses import dataclass, field
from typing import Optional, Callable

try:
    from mac_vendor_lookup import MacLookup
    _mac_lookup = MacLookup()
    MAC_LOOKUP_AVAILABLE = True
except ImportError:
    MAC_LOOKUP_AVAILABLE = False

from services.ip_registry import normalize_mac


@dataclass
class ScanHost:
    ip: str
    mac: Optional[str] = None
    hostname: Optional[str] = None
    response_ms: Optional[float] = None
    manufacturer: Optional[str] = None
    is_alive: bool = False


class NetworkScanner:
    """Windows-native network scanner using ping + ARP table parsing."""

    def __init__(self, max_workers=50, ping_timeout_ms=1000, ping_count=1):
        self.max_workers = max_workers
        self.ping_timeout_ms = ping_timeout_ms
        self.ping_count = ping_count

    def ping_host(self, ip: str) -> tuple:
        """Ping a single host. Returns (ip, is_alive, response_ms)."""
        try:
            result = subprocess.run(
                ['ping', '-n', str(self.ping_count),
                 '-w', str(self.ping_timeout_ms), ip],
                capture_output=True, text=True, timeout=self.ping_timeout_ms / 1000 + 4,
            )
            # Check for reply (works for both Windows and MSYS)
            if result.returncode == 0 and ('Reply from' in result.stdout or
                                            'bytes from' in result.stdout):
                match = re.search(r'time[<=](\d+)\s*ms', result.stdout)
                ms = float(match.group(1)) if match else 0.0
                return (ip, True, ms)
            return (ip, False, None)
        except (subprocess.TimeoutExpired, Exception):
            return (ip, False, None)

    def ping_sweep(self, cidr: str,
                   progress_callback: Optional[Callable] = None) -> list:
        """Ping all hosts in a subnet concurrently."""
        network = ipaddress.IPv4Network(cidr, strict=False)
        hosts = [str(ip) for ip in network.hosts()]
        results = []

        with concurrent.futures.ThreadPoolExecutor(
            max_workers=self.max_workers
        ) as executor:
            futures = {executor.submit(self.ping_host, ip): ip for ip in hosts}
            completed = 0
            for future in concurrent.futures.as_completed(futures):
                result = future.result()
                results.append(result)
                completed += 1
                if progress_callback and completed % 5 == 0:
                    progress_callback(completed, len(hosts))

            # Final progress update
            if progress_callback:
                progress_callback(len(hosts), len(hosts))

        return results

    def harvest_arp_table(self) -> dict:
        """Parse the OS ARP table. Returns {ip: mac} dict."""
        try:
            result = subprocess.run(
                ['arp', '-a'], capture_output=True, text=True, timeout=10,
            )
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return {}

        arp_map = {}
        # Windows format: "  10.0.1.5       aa-bb-cc-dd-ee-ff     dynamic"
        win_pattern = re.compile(
            r'^\s*([\d.]+)\s+([0-9a-fA-F]{2}-[0-9a-fA-F]{2}-[0-9a-fA-F]{2}-'
            r'[0-9a-fA-F]{2}-[0-9a-fA-F]{2}-[0-9a-fA-F]{2})\s+\w+',
        )
        # Linux format: "host (10.0.1.5) at aa:bb:cc:dd:ee:ff [ether] on eth0"
        linux_pattern = re.compile(
            r'\(?([\d.]+)\)?\s+at\s+([0-9a-fA-F:]{17})',
        )

        for line in result.stdout.splitlines():
            match = win_pattern.match(line) or linux_pattern.search(line)
            if match:
                ip = match.group(1)
                mac = normalize_mac(match.group(2))
                if mac and not ip.endswith('.255') and mac != 'FF:FF:FF:FF:FF:FF':
                    arp_map[ip] = mac

        return arp_map

    def resolve_hostname(self, ip: str) -> Optional[str]:
        """Reverse DNS lookup."""
        try:
            hostname, _, _ = socket.gethostbyaddr(ip)
            return hostname
        except (socket.herror, socket.gaierror, OSError):
            return None

    def lookup_manufacturer(self, mac: str) -> Optional[str]:
        """Resolve MAC prefix to manufacturer name."""
        if not MAC_LOOKUP_AVAILABLE or not mac:
            return None
        try:
            return _mac_lookup.lookup(mac)
        except Exception:
            return None

    def scan_subnet(self, cidr: str,
                    progress_callback: Optional[Callable] = None) -> list:
        """Full scan: ping sweep -> ARP harvest -> DNS resolve -> OUI lookup.

        Progress is reported across all phases:
          - Phase 1 (ping sweep): 0-70% of total
          - Phase 2 (ARP + DNS + OUI): 70-100% of total

        Returns list of ScanHost for all alive hosts.
        """
        network = ipaddress.IPv4Network(cidr, strict=False)
        total_hosts = sum(1 for _ in network.hosts())

        # Phase 1: Ping sweep (0-70%)
        def ping_progress(completed, total):
            if progress_callback:
                # Scale ping progress to 0-70% of overall
                scaled = int(completed / total * 70) if total > 0 else 0
                progress_callback(scaled, 100)

        ping_results = self.ping_sweep(cidr, ping_progress)

        # Phase 2: ARP harvest (quick, bump to 75%)
        if progress_callback:
            progress_callback(72, 100)
        arp_map = self.harvest_arp_table()

        if progress_callback:
            progress_callback(75, 100)

        # Phase 3: DNS resolve + OUI lookup (75-100%)
        alive_hosts = [(ip, ms) for ip, is_alive, ms in ping_results if is_alive]
        alive_count = len(alive_hosts)

        results = []
        for i, (ip, response_ms) in enumerate(alive_hosts):
            mac = arp_map.get(ip)
            hostname = self.resolve_hostname(ip)
            manufacturer = self.lookup_manufacturer(mac) if mac else None

            results.append(ScanHost(
                ip=ip,
                mac=mac,
                hostname=hostname,
                response_ms=response_ms,
                manufacturer=manufacturer,
                is_alive=True,
            ))

            if progress_callback and alive_count > 0 and (i + 1) % 3 == 0:
                # Scale DNS/OUI progress to 75-100%
                scaled = 75 + int((i + 1) / alive_count * 25)
                progress_callback(scaled, 100)

        if progress_callback:
            progress_callback(100, 100)

        # Sort by IP
        results.sort(key=lambda h: ipaddress.IPv4Address(h.ip))
        return results
