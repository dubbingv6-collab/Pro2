# XG Alertas Pro

BSD Football API v2 üzerinden canlı futbol maçlarını izleyen xG tabanlı Telegram alarm sistemi.

## Özellikler
- Ölçülmüş xG ile canlı alarm kuralları
- Alarm anındaki xG, şut, isabetli şut, momentum, dakika, skor ve lig kaydı
- `data` branch üzerinde kalıcı JSON alarm geçmişi
- Son 60 tamamlanmış alarmın başarı yüzdesi
- Maç/ilk yarı sonucu belli olduğunda Telegram bildirimi
- Her gün 00:05 Türkiye saatinde günlük ve haftalık Telegram özeti

## GitHub kurulumu
Repository Settings → Secrets and variables → Actions → New repository secret:
- `BSD_API_TOKEN`
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

Actions sekmesinden `xG Live Alerts` workflow'unu elle çalıştırarak test edebilirsin.
`Daily Telegram Summary` workflow'u da elle tetiklenebilir.

## Kalıcı geçmiş
İlk başarılı Actions çalışmasında `data` branch'i oluşturulur ve `data/alert_log.json` burada tutulur. Workflow `contents: write` izni kullanır.

## Colab
`Pro2_colab_uploader.ipynb` defteri ZIP proje dosyalarını GitHub reposuna yüklemek içindir.
