from __future__ import annotations

import logging

import httpx

from market_intelligence.config import Settings, get_settings
from market_intelligence.database.models import PriceAlert

logger = logging.getLogger(__name__)


class TelegramNotifier:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()

    @property
    def enabled(self) -> bool:
        return bool(self.settings.telegram_bot_token and self.settings.telegram_chat_id)

    def send_many(self, alerts: list[PriceAlert]) -> None:
        if not self.enabled or not alerts:
            return

        for alert in alerts:
            self.send_alert(alert)

    def send_alert(self, alert: PriceAlert) -> None:
        product_name = alert.product.name if alert.product else f"product #{alert.product_id}"
        text = (
            f"Market alert: {alert.alert_type}\n"
            f"Product: {product_name}\n"
            f"Old: {alert.old_value}\n"
            f"New: {alert.new_value}\n"
            f"Change: {alert.change_percent or 0}%"
        )
        url = f"https://api.telegram.org/bot{self.settings.telegram_bot_token}/sendMessage"

        try:
            response = httpx.post(
                url,
                json={"chat_id": self.settings.telegram_chat_id, "text": text},
                timeout=10,
            )
            response.raise_for_status()
        except Exception as exc:
            logger.warning("Telegram alert delivery failed: %s", exc)
