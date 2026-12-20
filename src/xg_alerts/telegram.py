import logging
import requests

logger = logging.getLogger(__name__)


class TelegramNotifier:
    def __init__(self, bot_token, chat_id, timeout=15):
        if not bot_token:
            raise ValueError("TELEGRAM_BOT_TOKEN bulunamadı.")
        if not chat_id:
            raise ValueError("TELEGRAM_CHAT_ID bulunamadı.")
        self.url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        self.chat_id = chat_id
        self.timeout = max(1, float(timeout))
        self.session = requests.Session()

    def _send_text(self, message):
        try:
            response = self.session.post(
                self.url, json={"chat_id": self.chat_id, "text": message},
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            if not isinstance(result, dict) or result.get("ok") is not True:
                logger.error("Telegram mesajı kabul edilmedi: %s",
                             result.get("description", "Bilinmeyen hata")
                             if isinstance(result, dict) else "Geçersiz yanıt")
                return False
            return True
        except (requests.RequestException, ValueError, TypeError):
            logger.exception("Telegram mesajı gönderilemedi.")
            return False

    def send_test(self):
        return self._send_text("✅ xG ALERTS TEST\\nTelegram bağlantısı başarılı.")

    @staticmethod
    def _v(value):
        return "-" if value is None else str(value)

    def format_message(self, alert):
        message = (
            "⚽ xG ALARMI\\n\\n"
            f"🏟 {alert.get('home', 'Bilinmiyor')} - {alert.get('away', 'Bilinmiyor')}\\n"
            f"📊 Piyasa: {alert.get('name', 'Bilinmiyor')}\\n"
            f"🏆 Lig: {alert.get('league') or 'Bilinmiyor'}\\n"
            f"⏱ Dakika: {self._v(alert.get('minute'))} | Skor: {alert.get('score', '-')}\\n"
            f"📈 xG: {self._v(alert.get('home_xg'))} - {self._v(alert.get('away_xg'))}\\n"
            f"🎯 İsabetli şut: {self._v(alert.get('home_sot'))} - {self._v(alert.get('away_sot'))}\\n"
            f"⚽ Toplam şut: {self._v(alert.get('home_shots'))} - {self._v(alert.get('away_shots'))}\\n"
            f"🔥 Momentum (5 dk): {self._v(alert.get('home_momentum_5'))} / {self._v(alert.get('away_momentum_5'))}\\n\\n"
            f"{alert.get('history_text', '')}\\n\\n"
            "📌 Kural koşulları iki farklı veri kontrolünde doğrulandı.\\n"
            "⚠️ İstatistiksel sinyal; bahis garantisi değildir."
        )
        return message[:3990] + "..." if len(message) > 4000 else message

    def send(self, alert):
        return self._send_text(self.format_message(alert))

    def send_result(self, row):
        result = row.get("result")
        label = "TUTTU ✅" if result == "won" else (
            "YATTI ❌" if result == "lost" else "SONUÇ BELİRSİZ ⚪"
        )
        score = row.get("final_score") or row.get("ht_score") or "-"
        return self._send_text(
            f"🏁 ALARM SONUCU\\n\\n{label}\\n"
            f"🏟 {row.get('home', '?')} - {row.get('away', '?')}\\n"
            f"📊 {row.get('name', row.get('market', '?'))}\\n"
            f"🔢 Sonuç skoru: {score}\\n"
            f"⏱ Alarm dakikası: {row.get('minute', '-')}"
        )

    def send_many(self, alerts):
        return [self.send(alert) for alert in alerts]
