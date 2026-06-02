# netwatch

Real-time network device monitor with web dashboard and alerting. Pings all hosts on a subnet every N seconds, tracks uptime history, and sends alerts when a device goes down.

## Problem

Small businesses, schools, and home labs have no visibility into their network. A router reboots, a switch port dies, a printer goes offline — nobody knows until someone complains. Commercial tools (PRTG, Zabbix) are overkill. netwatch deploys in minutes on any machine with Python.

## Features

- Auto-discovers live hosts on a subnet via ping sweep
- Tracks uptime % and response time per host
- Web dashboard (plain HTML + SSE for live updates, no JS framework)
- Alert when a host goes down or comes back up (desktop notification + optional email)
- SQLite history — survives restarts, shows 24h uptime per host
- Optional SNMP polling for managed switches and routers

## Dashboard preview

```
Subnet: 192.168.1.0/24 — 23 hosts alive, 1 down

HOST              STATUS   UPTIME    LATENCY   LAST SEEN
192.168.1.1       ✓ UP     99.8%     1.2ms     now
192.168.1.10      ✓ UP     100%      0.8ms     now
192.168.1.42      ✗ DOWN   97.1%     —         2m ago   ← ALERT
192.168.1.100     ✓ UP     100%      2.1ms     now
```

## Architecture

```
   network ──► scanner.py ──► SQLite ──► notifier (email/desktop)
                                 │
   browser ◄── FastAPI dashboard (SSE live updates)
```

## Quick start

```bash
git clone https://github.com/evilkobayashi/netwatch
cd netwatch
pip install -r requirements.txt
cp .env.example .env   # edit subnet + alert settings
python app.py
# open http://localhost:8000
```

## Docker

```bash
docker compose up -d
```

## Configuration (.env)

```env
SUBNET=192.168.1.0/24
SCAN_INTERVAL=30
ALERT_EMAIL=you@example.com
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=you@gmail.com
SMTP_PASS=app-password
DESKTOP_ALERTS=true
```

## Real-world use cases

- **Schools**: monitor lab PCs and projectors — know instantly when a workstation dies
- **Small offices**: track printers, NAS, IP phones without enterprise software
- **Home lab**: watch Proxmox nodes, Pi-hole, NAS from one page
- **Small NOCs**: basic CPE uptime monitoring

## Stack

`Python 3.10+` `FastAPI` `SQLite` `ICMP/ping` `Server-Sent Events` `Docker`
