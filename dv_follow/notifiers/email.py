import smtplib
from email.message import EmailMessage

from . import Notifier
from ..models import StatusResult


class EmailNotifier(Notifier):
    def __init__(
        self,
        smtp_host: str,
        smtp_port: int,
        username: str,
        password: str,
        to: str,
        **_kwargs: object,
    ) -> None:
        self.smtp_host = smtp_host
        self.smtp_port = int(smtp_port)
        self.username = username
        self.password = password
        self.to = to

    def notify(self, result: StatusResult, changed: bool) -> None:
        if not changed:
            return

        label = result.case.label or result.case.confirmation_number
        selected = "SELECTED" if result.selected else "Not selected"

        msg = EmailMessage()
        msg["Subject"] = f"DV Lottery Update: {label} — {selected}"
        msg["From"] = self.username
        msg["To"] = self.to
        msg.set_content(
            f"Case: {label}\n"
            f"Status: {selected}\n\n"
            f"{result.status_text}\n\n"
            f"Checked at: {result.timestamp.isoformat()}"
        )

        with smtplib.SMTP(self.smtp_host, self.smtp_port) as smtp:
            smtp.starttls()
            smtp.login(self.username, self.password)
            smtp.send_message(msg)
