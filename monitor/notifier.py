import os, smtplib
from email.message import EmailMessage

def notify_down(ip: str):
    _send(f"[netwatch] HOST DOWN: {ip}", f"Host {ip} is unreachable.")
    _desktop(f"HOST DOWN: {ip}")

def notify_up(ip: str):
    _send(f"[netwatch] HOST UP: {ip}", f"Host {ip} is back online.")
    _desktop(f"HOST UP: {ip}")

def _send(subject: str, body: str):
    to = os.getenv("ALERT_EMAIL", "")
    if not to:
        return
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = os.getenv("SMTP_USER", "")
    msg["To"] = to
    msg.set_content(body)
    try:
        with smtplib.SMTP(os.getenv("SMTP_HOST", ""), int(os.getenv("SMTP_PORT", "587"))) as s:
            s.starttls()
            s.login(os.getenv("SMTP_USER", ""), os.getenv("SMTP_PASS", ""))
            s.send_message(msg)
    except Exception as e:
        print(f"[notifier] email error: {e}")

def _desktop(msg: str):
    if os.getenv("DESKTOP_ALERTS", "false").lower() != "true":
        return
    try:
        import platform
        if platform.system() == "Linux":
            os.system(f'notify-send "netwatch" "{msg}"')
        elif platform.system() == "Darwin":
            os.system(f'osascript -e \'display notification "{msg}" with title "netwatch"\'')
        elif platform.system() == "Windows":
            from plyer import notification
            notification.notify(title="netwatch", message=msg, timeout=5)
    except Exception:
        pass
