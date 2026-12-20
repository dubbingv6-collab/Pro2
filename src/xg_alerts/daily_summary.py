"""Günlük Telegram özeti ve haftalık kümülatif performans."""

from datetime import datetime, timedelta, timezone
import os

from .telegram import TelegramNotifier
from .tracker import load_rows

TR_TZ = timezone(timedelta(hours=3))


def build_daily_summary(rows, now=None):
    now = now or datetime.now(TR_TZ)

    today = now.date()
    week_start = today - timedelta(days=today.weekday())

    def belongs(row, start, end):
        stamp = row.get("sent_at")

        if stamp is None:
            return False

        day = datetime.fromtimestamp(
            float(stamp), TR_TZ
        ).date()

        return start <= day <= end

    today_rows = [
        row for row in rows
        if belongs(row, today, today)
    ]

    week_rows = [
        row for row in rows
        if belongs(row, week_start, today)
    ]

    def stats(items):
        won = sum(row.get("result") == "won" for row in items)
        lost = sum(row.get("result") == "lost" for row in items)
        unknown = sum(row.get("result") == "unknown" for row in items)
        opened = sum(row.get("result") is None for row in items)

        completed = won + lost
        rate = f"%{100 * won / completed:.1f}" if completed else "—"

        return won, lost, unknown, opened, rate

    daily = stats(today_rows)
    weekly = stats(week_rows)

    return (
        f"📊 PRO2 | GÜNLÜK xG ÖZETİ\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"📅 Tarih: {today.isoformat()}\n"
        f"🔔 Alarm sayısı: {len(today_rows)}\n"
        f"✅ Tuttu: {daily[0]}\n"
        f"❌ Yattı: {daily[1]}\n"
        f"⚪ Belirsiz: {daily[2]}\n"
        f"⏳ Açık: {daily[3]}\n"
        f"🎯 Başarı oranı: {daily[4]}\n\n"
        f"📈 HAFTALIK PERFORMANS\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📅 {week_start.isoformat()} – {today.isoformat()}\n"
        f"🔔 Alarm sayısı: {len(week_rows)}\n"
        f"✅ Tuttu: {weekly[0]}\n"
        f"❌ Yattı: {weekly[1]}\n"
        f"⚪ Belirsiz: {weekly[2]}\n"
        f"⏳ Açık: {weekly[3]}\n"
        f"🎯 Başarı oranı: {weekly[4]}"
    )


def main():
    notifier = TelegramNotifier(
        os.getenv("TELEGRAM_BOT_TOKEN"),
        os.getenv("TELEGRAM_CHAT_ID"),
    )

    try:
        rows = load_rows("data/alert_log.json")
        message = build_daily_summary(rows)

        if not notifier._send_text(message):
            raise SystemExit("Günlük özet Telegram'a gönderilemedi.")
    finally:
        notifier.session.close()


if __name__ == "__main__":
    main()
