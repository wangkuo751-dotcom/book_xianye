from __future__ import annotations

import base64
import json
import os
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

import httpx
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding


SANDBOX_GATEWAY = "https://openapi-sandbox.dl.alipaydev.com/gateway.do"


class AlipayConfigError(RuntimeError):
    pass


class AlipaySandboxService:
    def __init__(self) -> None:
        self._load_env_file()
        self.gateway = os.getenv("ALIPAY_GATEWAY", SANDBOX_GATEWAY).strip() or SANDBOX_GATEWAY
        self.app_id = os.getenv("ALIPAY_APP_ID", "").strip()
        self.private_key_text = os.getenv("ALIPAY_APP_PRIVATE_KEY", "").strip()
        self.return_url = os.getenv("ALIPAY_RETURN_URL", "http://127.0.0.1:5173/#/pages/member/orders").strip()
        self.notify_url = os.getenv("ALIPAY_NOTIFY_URL", "").strip()
        self.enable_remote_call = os.getenv("ALIPAY_ENABLE_REMOTE_CALL", "false").lower() == "true"

    def create_page_pay_url(self, order_id: str, total: float | Decimal, subject: str) -> dict[str, Any]:
        self._require_config()
        biz_content = {
            "out_trade_no": order_id,
            "product_code": "FAST_INSTANT_TRADE_PAY",
            "total_amount": self._amount(total),
            "subject": subject,
        }
        params = self._base_params("alipay.trade.page.pay", biz_content)
        if self.return_url:
            params["return_url"] = self.return_url
        if self.notify_url:
            params["notify_url"] = self.notify_url
        signed = self._sign_params(params)
        return {
            "gateway": self.gateway,
            "payUrl": f"{self.gateway}?{urlencode(signed)}",
            "request": signed,
        }

    def refund(self, order_id: str, total: float | Decimal, reason: str) -> dict[str, Any]:
        self._require_config()
        params = self._sign_params(
            self._base_params(
                "alipay.trade.refund",
                {
                    "out_trade_no": order_id,
                    "refund_amount": self._amount(total),
                    "refund_reason": reason or "闲页 SPACE 沙箱退款",
                },
            )
        )
        if not self.enable_remote_call:
            return {"mode": "sandbox-local", "request": params}
        response = httpx.post(self.gateway, data=params, timeout=10)
        response.raise_for_status()
        return {"mode": "sandbox-remote", "request": params, "response": response.json()}

    def _base_params(self, method: str, biz_content: dict[str, Any]) -> dict[str, str]:
        return {
            "app_id": self.app_id,
            "method": method,
            "format": "JSON",
            "charset": "utf-8",
            "sign_type": "RSA2",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "version": "1.0",
            "biz_content": json.dumps(biz_content, ensure_ascii=False, separators=(",", ":")),
        }

    def _sign_params(self, params: dict[str, str]) -> dict[str, str]:
        content = "&".join(f"{key}={params[key]}" for key in sorted(params) if params[key] and key != "sign")
        key = serialization.load_pem_private_key(self._private_key_pem(), password=None)
        signature = key.sign(content.encode("utf-8"), padding.PKCS1v15(), hashes.SHA256())
        return {**params, "sign": base64.b64encode(signature).decode("ascii")}

    def _private_key_pem(self) -> bytes:
        text = self.private_key_text.replace("\\n", "\n").strip()
        if "BEGIN PRIVATE KEY" in text:
            return text.encode("utf-8")
        compact = "".join(text.split())
        lines = [compact[index : index + 64] for index in range(0, len(compact), 64)]
        return ("-----BEGIN PRIVATE KEY-----\n" + "\n".join(lines) + "\n-----END PRIVATE KEY-----\n").encode("utf-8")

    def _require_config(self) -> None:
        if not self.app_id:
            raise AlipayConfigError("missing ALIPAY_APP_ID")
        if not self.private_key_text:
            raise AlipayConfigError("missing ALIPAY_APP_PRIVATE_KEY")

    @staticmethod
    def _amount(value: float | Decimal) -> str:
        return f"{Decimal(str(value)).quantize(Decimal('0.01'))}"

    @staticmethod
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
