import json
import re
from openai import OpenAI
from pydantic import ValidationError
import config


from schema import (
    CrisisInput,
    CrisisAnalysisReport,
    CrisisTurnResponse,
    CrisisTurnRequests,
    TheratLevel,
)


# omniroute api olusturur . Her fonksiyonda tekrar tekrar .env okumak yerine ana merkezden cagrilir(base_url, api_key) yapisi
def _get_client() -> tuple[OpenAI, config.AppConfig]:
    cfg = config.get_config()
    client = OpenAI(
        base_url=cfg.omniroute_base_url,
        api_key=cfg.omniroute_api_key,
        timeout=30.00,  # model takilirsa infinite beklememesi icin timeout
    )
    return client, cfg


def _extract_json_block(raw_text: str) -> str:
    # kullandigimiz model omnitronun <think> satirlarini silmek icin

    # <think> icindeki dusunce metnini sildir
    cleaned = re.sub(r"<think>.*?</think>", "", raw_text, flags=re.DOTALL).strip()
    # model cevabi json{...} icine aldiysa suslu parantez icindekini cektirir
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, flags=re.DOTALL)
    if fenced:
        return fenced.group(1).strip()
    # kod blogu yoksa bile {} icindeki datayi ceker
    brace_match = re.search(r"(\{.*\})", cleaned, flags=re.DOTALL)
    if brace_match:
        return brace_match.group(1).strip()

    return cleaned


def build_fallback_report(
    payload: CrisisInput, reason: str = "API a ulasilamiyor"
) -> CrisisAnalysisReport:
    # oldu da internet gitti ve ya aradaki api larda bir sorun olustu o anda anlamli bir rapor ortaya cikartir
    score = 35  # taban risk bu puan risk ihtimallerine gore artacaktir.
    hazards: list[str] = []
    steps: list[str] = []

    if payload.magnetude_estimate and payload.magnetude_estimate >= 6.0:
        score += 20
        hazards.append(f"yuksek siddetli deprem {payload.magnetude_estimate}")
    # eger yapisal hasar tetiklendiyse burayi dondur
    if payload.telemetry.structural_damage:
        score += 20
        hazards.append(f"yapisal hasar")
        steps.append(
            f"1. AFAD {payload.district_zone} bolgesinde yikim ihtimali yuksek binayi tahliye et "
        )
    # dogalgaz vana basinci yuzde 15 uzerindeyse vananin kapanmasini tetikler
    if (payload.telemetry.gas_pressure_drop_pct or 0.0) >= 15.00:
        score += 20
        hazards.append(
            f"dogalgaz basincinda {payload.telemetry.gas_pressure_drop_pct} basinc dususu var patlama ve yangin riski"
        )
        steps.append(f"2. Dogalgazin ilgili vanasini kapat")
    # elektrik kesintiisi ve jenerator yedeklemesi ile ilgili
    if payload.telemetry.power_outage:
        score += 10
        hazards.append(f"elektrik ve kominikasyon kesintisi")
        steps.append(
            "3. Kritik Tesisler icin jenerator ve yedeklenmis haberlesme sistemlerini devreye al"
        )
        # hic bir tetiklenme yoksa bile bos donmesinin
    if not hazards:
        hazards.append("sismik hareketlenme ve ihbar/yardim degerlendirmesi")
    if not steps:
         steps.append(
            f"1. Kriz Merkezi {payload.district_zone} icin sahaya kesif ekibi gonder "
        )

    score = min(max(score, 1), 100)

    # hesaplanan score degeriyle seviye belirleriz
    therat = (
        TheratLevel.CRITICAl
        if score >= 80
        else TheratLevel.HIGH if score >= 55 else TheratLevel.MEDIUM
    )

    return CrisisAnalysisReport(
        incident_title=f"{payload.district_zone} - Acil Durum Kriz Raporu",
        affected_zone=payload.district_zone,
        theratLevel=therat,
        priority_score=score,
        primary_hazards=hazards,
        signal_correlation=f"Yedek motor ile uretildi ({reason}), {len(payload.citizen_report)} adet saha rapor ulastirildi",
        action_plan="\n".join(steps),
        verification_questions=[
            "Kritik Altyapi Noktalarindan canli saha tespiti alindi mi",
            "Gaz arizase ve elektrik kesintisi ihbari var mi ",
        ],
        public_advisory="resmi bir duyuru gelene kadar evlerinizden uzak durunuz",
    )


def analyse_crisis(payload: CrisisInput, max_retries: int = 2) -> CrisisAnalysisReport:
    # ana kriz ai fonksiyonu , hem ihbarlari hem vatandastan gelecek verileri pydantic kriz raporuna donusturmek icin
    client, cfg = _get_client()
    # pydantic modelinin json semasini cikarip veriyoruz bu sayede alan isimlerini veri tiplerini kafasina gore uydurmasin
    schema_json = json.dumps(
        CrisisAnalysisReport.model_json_schema(), ensure_ascii=False
    )

    system_promt = (
        "Sen bir afet ve kriz yonetimi destek yapay zekasisin"
        "sana verilen deprem, sensor telemetrilerini ve vatandas ihbarlarini kontrol et"
        "sadece asagidaki JSON semasina %100 uygun gecerli bir JSON nesnesi dondur; "
        "baska hic bir markdown yazma \n"
        f"JSON SEMASI :\n{schema_json}"
    )

    messages = [
        {"role": "system", "content": system_promt},
        {
            "role": "user",
            "content": f"Kriz Verisi :\n{payload.model_dump_json(indent=2)}",
        },
    ]

    last_error = ""
    # model ilk denemede yanlis tip gonderirse ikinci denemesinde duzeltmesini isteyecegiz(max_retries) kadar denemeli
    for _ in range(max_retries + 1):
        try:
            response = client.chat.completions.create(
                model=cfg.omniroute_model,
                messages=messages,
                temperature=0.2,  # Dusuk sicaklikta kuralli json uretimi saglanir sadece yaraticilik dusuyor.
            )
            raw_content = response.choices[0].message.content or ""
            json_str = _extract_json_block(raw_content)
            # gelen datayi pydantic iler dogrular hata yoksa nesneyi dondurur
            return CrisisAnalysisReport.model_validate_json(json_str)
        except (ValidationError, json.JSONDecodeError) as e:
            # sema veya json hatasi varsa bunu konusmaya dahil ediyoruz
            last_error = str(e)
            messages.append(
                {
                    "role": "user",
                    "content": f"Urettigin JSON sema dogrulamasindan gecmedi. Hata:\n{last_error}\nSadece duzeltilmis gecerli JSON dondur.",
                }
            )
        except Exception as e:
            # Ag kopmasi api bozulmalarina karsi dogrudan fallbacke gecsin
            return build_fallback_report(payload, reason=f"baglanti hatasi:{e}")
        # eger denemelere ragmen sistem dogru jsonu uretmezse fallback de kalmaya devam eder
    return build_fallback_report(
        payload, reason=f"Sema dogrulamasi basarisiz {last_error[:120]}"
    )

def chat_with_operator(req: CrisisTurnRequests) -> CrisisTurnResponse:
        """kriz raporu uzerinden operatorle birden cok sohbet yapmami saglayacak fonksiyon
        konuyla bagintili baska sorulari da eski bilgilerden yanitlasin
        """
        client, cfg = _get_client()

        system_promt = (
            "Sahadaki kriz yonetimi ekibine destek veren yapay zeka asistanisin"
            "Asagidaki onayli kriz analiz raporunu temel alarak operatorun sorularina kisa, net ve uygulanabilir yanitlar ver.\n"
            f"AKTIF KRIZ RAPORU:\n{req.report.model_dump_json(indent=2)}"
        )
        # onceki operatorun konusma gecmisile yeni konusmalari birlestiriyoruz
        messages: list[dict[str, str]] = [{"role": "system", "content": system_promt}]
        messages.extend(req.history)
        messages.append({"role": "user", "content": req.user_message})

        response = client.chat.completions.create(
            model=cfg.omniroute_model,
            messages=messages,
            temperature=0.3,
        )

        reply_text = (response.choices[0].message.content or "").strip()

        # sohbet yanitinda da <think> leri temizle
        reply_text = re.sub(
            r"<think>.*?</think>", "", reply_text, flags=re.DOTALL
        ).strip()

        # arayuz icin gecmis temizleyeliom
        new_history = list(req.history) + [
            {"role": "user", "content": req.user_message},
            {"role": "assistant", "content": reply_text},
        ]

        return CrisisTurnResponse(
            session_id=req.session_id,
            reply=reply_text,
            updated_history=new_history,
        )
