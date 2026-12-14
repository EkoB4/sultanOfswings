from schema import CrisisInput, CrisisTurnRequests, sensorTelemetry
from engine import analyse_crisis, chat_with_operator

report = analyse_crisis(
    CrisisInput(
        district_zone="Kadikoy Merkez",
        magnetude_estimate=6.4,
        citizen_report=["Yogun gaz kokusu var", "Ana caddede trafo patladi"],
        telemetry=sensorTelemetry(
            gas_pressure_drop_pct=28.5,
            power_outage=True,
            structural_damage=True,
        ),
    )
)

history = []

while True : 
    msg = input("Sorunuyaz. . . (cikmak icin q)").strip()
    if not msg or msg.lower == 'q':
        break
    turn = chat_with_operator(CrisisTurnRequests(session_id="local-chat",user_message=msg,report=report,history=history))
    history = turn.updated_history
    print("\nAssistant", turn.reply, "\n")
    