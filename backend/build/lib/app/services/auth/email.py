import smtplib
import ssl
from email.message import EmailMessage
from typing import Any


def send_password_reset_email(config: Any, recipient: str, reset_url: str) -> None:
    host = config["SMTP_HOST"]
    sender = config["SMTP_FROM"]
    if not host or not sender:
        raise RuntimeError("SMTP_HOST e SMTP_FROM devem ser configurados para recuperação de senha.")

    message = EmailMessage()
    message["Subject"] = "Redefinição de senha — HBDV 3D Studio"
    message["From"] = sender
    message["To"] = recipient
    message.set_content(
        "Recebemos uma solicitação para redefinir sua senha do HBDV 3D Studio.\n\n"
        f"Use este link em até {config['RESET_TOKEN_MINUTES']} minutos:\n{reset_url}\n\n"
        "Se você não solicitou a redefinição, ignore esta mensagem."
    )

    context = ssl.create_default_context()
    with smtplib.SMTP(host, config["SMTP_PORT"], timeout=15) as server:
        if config["SMTP_USE_TLS"]:
            server.starttls(context=context)
        if config["SMTP_USERNAME"]:
            server.login(config["SMTP_USERNAME"], config["SMTP_PASSWORD"])
        server.send_message(message)
