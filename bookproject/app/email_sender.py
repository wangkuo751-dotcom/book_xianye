from __future__ import annotations

from dataclasses import dataclass
from email.message import EmailMessage
import os
from pathlib import Path
import smtplib


@dataclass(frozen=True)
class MailConfig:
    username: str
    password: str
    host: str = "smtp.qq.com"
    port: int = 587
    from_name: str = "闲页 SPACE"
    starttls: bool = True


def get_mail_config() -> MailConfig | None:
    _load_env_file()
    username = os.getenv("MAIL_USERNAME", "").strip()
    password = os.getenv("MAIL_PASSWORD", os.getenv("MAIL_AUTH_CODE", "")).strip()
    if not username or not password:
        return None
    return MailConfig(
        username=username,
        password=password,
        host=os.getenv("MAIL_SERVER", os.getenv("MAIL_HOST", "smtp.qq.com")).strip() or "smtp.qq.com",
        port=int(os.getenv("MAIL_PORT", "587")),
        from_name=os.getenv("MAIL_FROM_NAME", "闲页 SPACE").strip() or "闲页 SPACE",
        starttls=_truthy(os.getenv("MAIL_STARTTLS", "true")),
    )


def send_verification_code(email: str, code: str, purpose: str) -> bool:
    if _truthy(os.getenv("MAIL_DISABLE_SEND", "false")):
        return False
    config = get_mail_config()
    if config is None:
        return False

    purpose_label = "注册" if purpose == "register" else "登录"
    message = EmailMessage()
    message["Subject"] = f"闲页 SPACE 验证码：{code}"
    message["From"] = f"{config.from_name} <{config.username}>"
    message["To"] = email
    message.set_content(
        "\n".join(
            [
                f"你的闲页 SPACE {purpose_label}验证码是：{code}",
                "",
                "验证码 10 分钟内有效，请不要转发给他人。",
            ]
        )
    )

    with smtplib.SMTP(config.host, config.port, timeout=10) as smtp:
        if config.starttls:
            smtp.starttls()
        smtp.login(config.username, config.password)
        smtp.send_message(message)
    return True


def _load_env_file() -> None:
    env_path = Path(__file__).resolve().parents[1] / ".env"
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip().lstrip("\ufeff"), value.strip().strip('"').strip("'"))


def _truthy(value: str) -> bool:
    return value.strip().lower() in {"1", "true", "yes", "on"}
