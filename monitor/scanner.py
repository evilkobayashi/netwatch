import asyncio, socket, time
from icmplib import async_ping
from monitor.db import upsert_host
from monitor.notifier import notify_down, notify_up

class Scanner:
    def __init__(self, subnet: str, interval: int):
        self.subnet = subnet
        self.interval = interval
        self._prev_status: dict[str, bool] = {}

    async def _ping(self, ip: str) -> tuple[bool, float | None]:
        try:
            result = await async_ping(ip, count=2, timeout=1, privileged=False)
            return result.is_alive, result.avg_rtt if result.is_alive else None
        except Exception:
            return False, None

    def _hostname(self, ip: str) -> str:
        try:
            return socket.gethostbyaddr(ip)[0]
        except Exception:
            return ip

    async def _sweep(self):
        import ipaddress
        net = ipaddress.ip_network(self.subnet, strict=False)
        tasks = [self._ping(str(host)) for host in net.hosts()]
        results = await asyncio.gather(*tasks)
        hosts = list(net.hosts())
        for host, (alive, latency) in zip(hosts, results):
            ip = str(host)
            upsert_host(ip, self._hostname(ip), alive, latency)
            prev = self._prev_status.get(ip)
            if prev is True and not alive:
                notify_down(ip)
            elif prev is False and alive:
                notify_up(ip)
            self._prev_status[ip] = alive

    async def run(self):
        while True:
            await self._sweep()
            await asyncio.sleep(self.interval)
