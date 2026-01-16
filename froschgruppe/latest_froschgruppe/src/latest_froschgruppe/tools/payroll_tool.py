from __future__ import annotations

from typing import Dict, Any
import json
import os

from crewai.tools import BaseTool

DATA_DIR = os.getenv("DATA_DIR", "data")
STATE_FILE = os.path.join(DATA_DIR, "payroll.json")


def _load() -> Dict[str, Any]:
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(STATE_FILE):
        return {"workers": {}, "logs": []}
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(state: Dict[str, Any]) -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


class PayrollTool(BaseTool):
    """
    CrewAI Tool: Plan and track minijob budget (450€ assumption).
    Stored locally as JSON in DATA_DIR/payroll.json.
    """

    name: str = "Payroll & Budget (450€)"
    description: str = (
        "Plant und trackt Minijob-Budget (450€ Annahme). "
        "Aktionen: plan, add_worker, log_hours, report."
    )

    def _run(self, action: str, payload_json: str = "{}") -> str:
        state = _load()
        payload = json.loads(payload_json or "{}")

        if action == "plan":
            monthly_cap = float(payload.get("monthly_cap", 450))
            hourly_rate = float(payload.get("hourly_rate", 12))
            max_hours = monthly_cap / hourly_rate if hourly_rate > 0 else 0
            return (
                "## 450€-Plan\n"
                f"- Monatsbudget: **{monthly_cap:.2f}€**\n"
                f"- Stundenlohn: **{hourly_rate:.2f}€**\n"
                f"- Max Stunden/Monat pro Person: **{max_hours:.2f}h**\n"
                "\nTipp: Für Schichten à 3h sind das ca. "
                f"**{max_hours/3:.1f} Schichten/Monat**."
            )

        if action == "add_worker":
            name = payload.get("name", "").strip()
            hourly_rate = float(payload.get("hourly_rate", 12))
            monthly_cap = float(payload.get("monthly_cap", 450))
            if not name:
                return "❌ name fehlt"
            state["workers"][name] = {"hourly_rate": hourly_rate, "monthly_cap": monthly_cap}
            _save(state)
            return f"✅ Worker angelegt: {name} ({hourly_rate}€/h, cap {monthly_cap}€)"

        if action == "log_hours":
            name = payload.get("name", "").strip()
            hours = float(payload.get("hours", 0))
            date = payload.get("date", "").strip()  # "2026-03-14"
            note = payload.get("note", "").strip()
            if not name or hours <= 0:
                return "❌ name/hours ungültig"
            state["logs"].append({"name": name, "hours": hours, "date": date, "note": note})
            _save(state)
            return f"✅ Stunden geloggt: {name} – {hours}h ({date})"

        if action == "report":
            # sehr einfache Summen
            sums: Dict[str, float] = {}
            for row in state["logs"]:
                sums[row["name"]] = sums.get(row["name"], 0.0) + float(row["hours"])

            lines = ["## Payroll Report", "| Name | Hours | Est. € | Cap € |", "|---|---:|---:|---:|"]
            for name, hrs in sums.items():
                w = state["workers"].get(name, {"hourly_rate": 12, "monthly_cap": 450})
                est = hrs * float(w["hourly_rate"])
                lines.append(
                    f"| {name} | {hrs:.2f} | {est:.2f} | {float(w['monthly_cap']):.2f} |"
                )

            if not sums:
                lines.append("\nKeine Logs vorhanden.")
            return "\n".join(lines)

        return f"❌ Unbekannte action: {action}"
