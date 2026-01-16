from __future__ import annotations

from typing import Dict, Any
import json
import os

from crewai.tools import BaseTool

DATA_DIR = os.getenv("DATA_DIR", "data")
STATE_FILE = os.path.join(DATA_DIR, "organizer.json")


def _load() -> Dict[str, Any]:
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(STATE_FILE):
        return {"todos": [], "volunteers": []}
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(state: Dict[str, Any]) -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


class OrganizerTool(BaseTool):
    """
    CrewAI Tool: Local organizer for todos and volunteers (stored as JSON).
    """

    name: str = "Organizer (To-Dos & Team)"
    description: str = (
        "Verwaltet To-Dos und Volunteer-Liste lokal (JSON). "
        "Aktionen: add_todo, list_todos, complete_todo, add_volunteer, list_volunteers."
    )

    def _run(self, action: str, payload_json: str = "{}") -> str:
        state = _load()
        payload = json.loads(payload_json or "{}")

        if action == "add_todo":
            title = payload.get("title", "").strip()
            priority = payload.get("priority", "M")
            if not title:
                return "❌ title fehlt"
            todo = {
                "id": f"T{len(state['todos'])+1:04d}",
                "title": title,
                "priority": priority,
                "done": False,
            }
            state["todos"].append(todo)
            _save(state)
            return f"✅ To-Do angelegt: {todo['id']} – {title} (Prio {priority})"

        if action == "list_todos":
            todos = state["todos"]
            if not todos:
                return "Keine To-Dos."
            lines = ["## To-Dos", "| ID | Prio | Done | Title |", "|---|---|---|---|"]
            for t in todos:
                lines.append(f"| {t['id']} | {t['priority']} | {t['done']} | {t['title']} |")
            return "\n".join(lines)

        if action == "complete_todo":
            tid = payload.get("id")
            for t in state["todos"]:
                if t["id"] == tid:
                    t["done"] = True
                    _save(state)
                    return f"✅ erledigt: {tid}"
            return f"❌ To-Do nicht gefunden: {tid}"

        if action == "add_volunteer":
            name = payload.get("name", "").strip()
            phone = payload.get("phone", "").strip()
            availability = payload.get("availability", "").strip()  # z.B. "Mo/Di ab 18 Uhr"
            if not name:
                return "❌ name fehlt"
            state["volunteers"].append(
                {"name": name, "phone": phone, "availability": availability}
            )
            _save(state)
            return f"✅ Volunteer hinzugefügt: {name}"

        if action == "list_volunteers":
            vols = state["volunteers"]
            if not vols:
                return "Keine Volunteers."
            lines = ["## Volunteers", "| Name | Phone | Availability |", "|---|---|---|"]
            for v in vols:
                lines.append(
                    f"| {v['name']} | {v.get('phone','')} | {v.get('availability','')} |"
                )
            return "\n".join(lines)

        return f"❌ Unbekannte action: {action}"
