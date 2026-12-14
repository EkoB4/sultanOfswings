
# BIRI - yanındaki asistanın

**BIRI**, deprem ve acil durum anlarında karmaşık çevre sinyallerini, sensör verilerini ve saha ihbarlarını anlamlandırarak kullanıcının yanında duran **bireysel kriz ve karar destek asistanıdır**. Amacı; bilgi kirliliği ve panik ortamında kullanıcıya mevcut riski net bir skorla özetlemek, adım adım uygulanabilir güvenlik aksiyonları sunmak ve anlık durum değişikliklerine göre rehberlik etmektir.

<img width="1728" height="2304" alt="Gemini_Generated_Image_spvw3fspvw3fspvw" src="https://github.com/user-attachments/assets/ed9a3d5d-2014-45c1-912b-d31c1930a728" />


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
