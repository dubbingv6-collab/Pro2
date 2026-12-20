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
        day = datetime.fromtimestamp(float(stamp), TR_TZ).date()
        return start <= day <= end

    today_rows = [r for r in rows if belongs(r, today, today)]
    week_rows = [r for r in rows if belongs(r, week_start, today)]

    def stats(items):
        won = sum(r.get("result") == "won" for r in items)
        lost = sum(r.get("result") == "lost" for r in items)
        unknown = sum(r.get("result") == "unknown" for r in items)
        opened = sum(r.get("result") is None for r in items)
        done = won + lost
        rate = f"%{100 * won / done:.1f}" if done else "-"
        return won, lost, unknown, opened, rate

    d, w = stats(today_rows), stats(week_rows)
    return (
        f"📊 GÜNLÜK xG ALARM ÖZETİ ({today.isoformat()})\\n\\n"
        f"Bugün: {len(today_rows)} alarm\\n"
        f"✅ Tuttu: {d[0]} | ❌ Yattı: {d[1]}\\n"
        f"⚪ Belirsiz: {d[2]} | ⏳ Açık: {d[3]}\\n"
        f"Başarı: {d[4]}\\n\\n"
        f"📅 HAFTALIK KÜMÜLATİF ({week_start.isoformat()} - {today.isoformat()})\\n"
        f"Alarm: {len(week_rows)}\\n"
        f"✅ Tuttu: {w[0]} | ❌ Yattı: {w[1]}\\n"
        f"⚪ Belirsiz: {w[2]} | ⏳ Açık: {w[3]}\\n"
        f"Başarı: {w[4]}"
    )


def main():
    notifier = TelegramNotifier(os.getenv("TELEGRAM_BOT_TOKEN"),
                                os.getenv("TELEGRAM_CHAT_ID"))
    try:
        if not notifier._send_text(build_daily_summary(load_rows("data/alert_log.json"))):
            raise SystemExit("Günlük özet Telegram'a gönderilemedi.")
    finally:
        notifier.session.close()


if __name__ == "__main__":
    main()
