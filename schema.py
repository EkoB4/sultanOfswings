from enum import Enum
from pydantic import BaseModel, Field


class theratLevel(str, Enum):  # kriz anindaki tehlike seviyeleri
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAl = "critical"


class sensorTelemetry(BaseModel):
    # simule ettigimiz sehirden gelen simule datalar
    gas_pressure_drop_pct: float | None = Field(
        default=None,
        ge=0.00,
        le=100.0,
        description="Dogalgaz basinci 0 ile 100 arasinda ",
    )
    power_outage: bool = Field(
        default=False,
        description="bolgedeki trafo ve elektrik kesintisi bilgisi",
    )
    structural_damage: bool = Field(
        default=False,
        description="bolgedeki yapisal hasar bilgisi",
    )
    raw_notes: str | None = Field(
        default=None,
        description="bolgedeki sensor notlari",
    )


class CrisisInput(BaseModel):
    # ai analiz motoruna gonderilecek ana paket
    district_zone: str = Field(
        ...,
        min_length=2,
        description="Zarara ugrayan sehrin bolgesel raporu",
    )
    magnetude_estimate: float | None = Field(
        default=None,
        ge=0.0,
        description="Depremin tahmini buyuklugu 6.5 gibi",
    )
    citizen_report: list[str] = Field(
        default_factory=list,
        description="Vatandaslardan ve operasyonculardan gelen bilgiler ",
    )
    telemetry: sensorTelemetry = Field(
        default_factory=sensorTelemetry,
        description="Simule edilen sensor datalari",
    )


class ActionSteps(BaseModel):
    # ai analizi ile aksiyon adimlari
    step_order: int = (Field(..., ge=1, description="uygulama sirasi 1. (En Kritik) "))
    unit: str = Field(
        ...,
        min_length=2,
        description="gorevlendirilecek birinler ve ekipler (itfaiye, polis, saglik, afad)",
    )
    insturactions: str = Field(
        ...,
        min_length = 3,
        description = "gorevlendirlecek ekibin yapacagi net isler",
    )
    urgency_level: theratLevel = Field(
        ...,
        description = "gorevin aciliyeti",
    )


class crysisAnalysisReport(BaseModel):
    # ai in olusturmasi gereken analiz raporu
    incident_title: str = Field(..., min_length=3, description="olayin kisa basligi")
    affected_zone: str = Field(..., min_length=2, description="analiz edilen bolge")
    threat_level: theratLevel = Field(..., description="genel tehlike seviyesi")
    priority_score: int = Field(
        ..., ge=1, le=100, description="1 ile 100 arasinda aciliyet puani"
    )
    primary_hazards: list[str] = Field(
        default_factory=list,
        description="ikincil riskler",
    )
    signal_correlation: str = Field(
        ...,
        min_length=3,
        description="sensor datalari ile vatandas arasindaki dogrulama ve korelasyon",
    )
    action_plan: str = Field(
        ..., min_length=1, description="oncelik sirasina gore aksiyon planlari"
    )
    verification_questions: list[str] = Field(
        default_factory=list,
        description="sahadan gelen ve kritik dogrulanmasi gereken sorular",
    )
    public_advisory: str = Field(
        ...,
        min_length=3,
        description="vatandaslara yonelik panik yaratmayan kisa metinler",
    )


class CrisisTurnRequests(BaseModel):
    # kriz raporu olusturduktan sonra operator sohbeti icin gonderilen model
    session_id: str = Field(..., min_length=1, description="oturum kimligi")
    user_message: str = Field(
        ..., min_length=1, description="operatorun yeni sorusu ve notu"
    )
    report: crysisAnalysisReport = Field(..., description="kullanilacak kriz raporu")
    history: list[dict[str, str]] = Field(
         default_factory=list, description="onceki mesaj gecmisi"
    )


class CrisisTurnResponse(BaseModel):
    # operator sohbetine verilen cevap modeli
    session_id: str = Field(..., description="oturum kimligi")
    reply: str = Field(..., description="asistanin urettigi cevap")
    updated_history: list[dict[str, str]] = Field(
        ..., description="yeni mesajlar eklenmis sohbet gecmisi"
    )
