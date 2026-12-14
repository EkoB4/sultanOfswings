
# BIRI - yanındaki asistanın

**BIRI**, deprem ve acil durum anlarında karmaşık çevre sinyallerini, sensör verilerini ve saha ihbarlarını anlamlandırarak kullanıcının yanında duran **bireysel kriz ve karar destek asistanıdır**. Amacı; bilgi kirliliği ve panik ortamında kullanıcıya mevcut riski net bir skorla özetlemek, adım adım uygulanabilir güvenlik aksiyonları sunmak ve anlık durum değişikliklerine göre rehberlik etmektir.


<img width="640" height="360" alt="Gemini_Generated_Gif_zaybrkzaybrkzayb" src="https://github.com/user-attachments/assets/54a05f95-f170-4afb-b8e8-c899ba552dc8" />


## Neden BIRI?

Kriz anlarında insanlar uzun, karmaşık metinler okumak yerine doğrudan *"Şu an durum ne kadar kritik ve ilk ne yapmalıyım?"* sorusuna net yanıt arar. BIRI bu ihtiyacı karşılamak için üç temel prensip üzerine kurulmuştur:

- **Panik Yaratmayan, Net Rehberlik:** Ham verileri (sarsıntı büyüklüğü, doğalgaz basınç düşüşü, elektrik kesintisi, yapısal hasar sinyalleri) analiz ederek anlaşılır bir tehdit seviyesi, `0–100` arası öncelik skoru ve sade aksiyon adımları üretir.
- **Canlı Durum Takibi (Simülasyon & Delta Analizi):** Ortam koşulları değiştikçe (örneğin artçı sarsıntı veya gaz kaçağı şüphesi eklendiğinde) önceki durum ile yeni durumu kıyaslar ve asistan olarak anlık uyarı verir.
- **Kesintisiz Çalışma (Yedek Karar Motoru):** Afet anında internet veya dış AI servislerinde kopma yaşansa bile uygulama çökmez; yerleşik kural tabanlı yedek motor devreye girerek kullanıcıyı yönlendirmeye devam eder.

## Proje Mimarisi

```text
.
├── server.py      # FastAPI sunucusu: Arayüz sunumu ve /api/analyse, /api/simulate-change, /api/chat uçları
├── engine.py      # LLM istemcisi, JSON ayrıştırma, bireysel asistan sohbeti ve yedek karar motoru
├── schema.py      # Veri doğrulama modelleri (CrisisInput, CrisisAnalysisReport, sohbet şemaları)
├── config.py      # API bağlantı ve model yapılandırması
└── index.html     # Bireysel asistan arayüzü (sohbet alanı, durum kartları ve canlı senaryo paneli)
