from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from schema import CrisisInput, CrisisAnalysisReport, CrisisTurnRequests
from engine import analyse_crisis, chat_with_operator

app = FastAPI(title="Crisis Command Center")


class SimulateDeltaRequest(BaseModel):
    label: str
    old_input: CrisisInput
    new_input: CrisisInput
    refresh_report: bool = False
    current_report: CrisisAnalysisReport | None = None
    history: list[dict[str, str]] = []


@app.get("/", response_class=HTMLResponse)
def serve_ui():
    html_path = Path(__file__).parent / "index.html"
    if html_path.exists():
        return html_path.read_text(encoding="utf-8")
    return "<h1>Crisis Command Center API Calisiyor</h1><p>/docs uzerinden test edebilirsin.</p>"


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/analyse")
def api_analyse(payload: CrisisInput):
    report = analyse_crisis(payload)
    is_fallback = "Yedek motor ile uretildi" in report.signal_correlation
    return {"report": report.model_dump(), "is_fallback": is_fallback}


@app.post("/api/simulate-change")
def api_simulate_change(req: SimulateDeltaRequest):
    report = (
        analyse_crisis(req.new_input)
        if (req.refresh_report or req.current_report is None)
        else req.current_report
    )
    is_fallback = "Yedek motor ile uretildi" in report.signal_correlation

    delta_msg = (
        f"[DURUM DEGISIKLIGI: {req.label}]\n"
        f"Onceki: buyukluk={req.old_input.magnetude_estimate}, "
        f"gaz_dususu={req.old_input.telemetry.gas_pressure_drop_pct}%, "
        f"elektrik_kesik={req.old_input.telemetry.power_outage}, "
        f"yapisal_hasar={req.old_input.telemetry.structural_damage}\n"
        f"Yeni: buyukluk={req.new_input.magnetude_estimate}, "
        f"gaz_dususu={req.new_input.telemetry.gas_pressure_drop_pct}%, "
        f"elektrik_kesik={req.new_input.telemetry.power_outage}, "
        f"yapisal_hasar={req.new_input.telemetry.structural_damage}\n"
        f"Bu degisimi degerlendir ve operatore kisa, net, panik yaratmayan bir aksiyon uyarisi ver."
    )

    try:
        turn = chat_with_operator(
            CrisisTurnRequests(
                session_id="web-command",
                user_message=delta_msg,
                report=report,
                history=req.history,
            )
        )
        return {
            "report": report.model_dump(),
            "is_fallback": is_fallback,
            "alert": turn.reply,
            "updated_history": turn.updated_history,
        }
    except Exception as e:
        fallback_alert = (
            f"Canli AI baglantisi kesik ({e}). Kural motoru guncellendi: "
            f"Risk seviyesi {report.threat_level.value.upper()} (Skor: {report.priority_score}/100)."
        )
        return {
            "report": report.model_dump(),
            "is_fallback": True,
            "alert": fallback_alert,
            "updated_history": req.history,
        }


@app.post("/api/chat")
def api_chat(req: CrisisTurnRequests):
    try:
        turn = chat_with_operator(req)
        return {"reply": turn.reply, "updated_history": turn.updated_history}
    except Exception as e:
        return {
            "reply": f"Baglanti hatasi nedeniyle canli yanit alinamadi ({e}). Aktif rapor uzerinden devam ediliyor.",
            "updated_history": req.history,
        }