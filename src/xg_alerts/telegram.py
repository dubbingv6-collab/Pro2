
import logging
import requests

logger = logging.getLogger(__name__)


class TelegramNotifier:
    def __init__(self, bot_token, chat_id, timeout=15):
        if not bot_token:
            raise ValueError("TELEGRAM_BOT_TOKEN bulunamadı.")

        if not chat_id:
            raise ValueError("TELEGRAM_CHAT_ID bulunamadı.")

        self.url = (
            f"https://api.telegram.org/bot{bot_token}/sendMessage"
        )
        self.chat_id = chat_id
        self.timeout = max(1, float(timeout))
        self.session = requests.Session()

    def _send_text(self, message):
        try:
            response = self.session.post(
                self.url,
                json={
                    "chat_id": self.chat_id,
                    "text": message,
                    "disable_web_page_preview": True,
                },
                timeout=self.timeout,
            )

            response.raise_for_status()
            result = response.json()

            if not result.get("ok"):
                logger.error("Telegram API hatası: %s", result)
                return False

            logger.info("Telegram mesajı gönderildi.")
            return True

        except requests.RequestException:
            logger.exception("Telegram mesajı gönderilemedi.")
            return False

        except ValueError:
            logger.exception("Telegram yanıtı JSON olarak okunamadı.")
            return False

    def send_test(self):
        message = (
            "✅ PRO2 | TELEGRAM BAĞLANTI TESTİ\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "Telegram bağlantısı başarılı.\n"
            "Canlı xG alarm sistemi hazır."
        )
        return self._send_text(message)

    @staticmethod
    def _v(value, digits=None):
        if value is None:
            return "—"

        try:
            if digits is not None:
                return f"{float(value):.{digits}f}"
        except (TypeError, ValueError):
            pass

        return str(value)

    def format_message(self, alert):
        home = alert.get("home", "Ev sahibi")
        away = alert.get("away", "Deplasman")

        market = (
            alert.get("name")
            or alert.get("market")
            or "Bilinmiyor"
        )

        minute = self._v(alert.get("minute"))
        score = alert.get("score", "—")
        league = alert.get("league", "Lig bilgisi yok")

        hxg = self._v(alert.get("home_xg"), 2)
        axg = self._v(alert.get("away_xg"), 2)

        hsot = self._v(alert.get("home_sot"))
        asot = self._v(alert.get("away_sot"))

        hshots = self._v(alert.get("home_shots"))
        ashots = self._v(alert.get("away_shots"))

        hm = self._v(alert.get("home_momentum_5"), 1)
        am = self._v(alert.get("away_momentum_5"), 1)

        try:
            total_xg = (
                float(alert["home_xg"])
                + float(alert["away_xg"])
            )
            total_xg_text = f"{total_xg:.2f}"
        except (KeyError, TypeError, ValueError):
            total_xg_text = "—"

        history = (
            alert.get("history_text")
            or "Henüz yeterli kayıt yok."
        )

        message = (
            "⚽ PRO2 | CANLI ALARM\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            f"🏟 {home} – {away}\n"
            f"🎯 Sinyal: {market}\n"
            f"🏆 Lig: {league}\n"
            f"⏱ Dakika: {minute} | Skor: {score}\n\n"
            "📊 MAÇ İSTATİSTİKLERİ\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"📈 xG: {hxg} – {axg}\n"
            f"🎯 İsabetli şut: {hsot} – {asot}\n"
            f"⚽ Toplam şut: {hshots} – {ashots}\n"
            f"🔥 Momentum (5 dk): {hm} – {am}\n"
            f"📊 Toplam xG: {total_xg_text}\n\n"
            "📚 GEÇMİŞ PERFORMANS\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"{history}\n\n"
            "✅ Koşullar iki ayrı veri kontrolünde doğrulandı.\n"
            "⚠️ İstatistiksel sinyaldir; bahis garantisi değildir."
        )

        return message[:3990]

    def send(self, alert):
        return self._send_text(
            self.format_message(alert)
        )

    def send_result(self, row):
        result = row.get("result")

        if result == "won":
            status = "TUTTU ✅"
        elif result == "lost":
            status = "YATTI ❌"
        else:
            status = "SONUÇ BELİRSİZ ⚪"

        message = (
            "🏁 PRO2 | MAÇ SONUCU\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            f"{status}\n"
            f"🏟 {row.get('home', '?')} – {row.get('away', '?')}\n"
            f"🎯 Piyasa: {row.get('name', 'Bilinmiyor')}\n"
            f"🔢 Son skor: {row.get('final_score', '—')}\n\n"
            "📊 Sonuç, kayıtlı alarm kuralına göre hesaplandı."
        )

        return self._send_text(message)

    def send_many(self, alerts):
        results = []

        for alert in alerts:
            results.append(self.send(alert))

        return all(results)
