from __future__ import annotations

from datetime import datetime, date, time, timedelta
import os

from crewai.tools import BaseTool

ARTIFACT_DIR = os.getenv("ARTIFACT_DIR", "artifacts")
os.makedirs(ARTIFACT_DIR, exist_ok=True)


def _ics_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _event(uid: str, dtstart: datetime, dtend: datetime, summary: str, description: str = "") -> str:
    return "\n".join(
        [
            "BEGIN:VEVENT",
            f"UID:{uid}",
            f"DTSTAMP:{datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}",
            f"DTSTART:{dtstart.strftime('%Y%m%dT%H%M%S')}",
            f"DTEND:{dtend.strftime('%Y%m%dT%H%M%S')}",
            f"SUMMARY:{_ics_escape(summary)}",
            f"DESCRIPTION:{_ics_escape(description)}",
            "END:VEVENT",
        ]
    )


class CalendarTool(BaseTool):
    name: str = "Calendar (ICS) – Migration & Schichten"
    description: str = (
        "Erstellt einen Basis-Kalender (ICS) für Froschwanderung: "
        "Wettercheck, Zaunkontrolle, Nachtpatrouille. Gibt Pfad zur ICS zurück."
    )

    def _run(
        self,
        region: str = "Deutschland",
        year: int = datetime.now().year,
        start_month: int = 2,
        start_day: int = 15,
        end_month: int = 4,
        end_day: int = 30,
    ) -> str:
        start = date(int(year), int(start_month), int(start_day))
        end = date(int(year), int(end_month), int(end_day))

        events = []
        cur = start
        idx = 0

        while cur <= end:
            idx += 1

            # Wettercheck täglich 17:00–17:10
            dt1 = datetime.combine(cur, time(17, 0))
            dt2 = datetime.combine(cur, time(17, 10))
            events.append(
                _event(
                    uid=f"weathercheck-{year}-{idx}@teich",
                    dtstart=dt1,
                    dtend=dt2,
                    summary="Frosch-Wettercheck (Trigger: milde Nacht + Regen)",
                    description=f"Region: {region}. Prüfe Abendtemp/Feuchte/Regen. Bei Aktivität: Nachtteam alarmieren.",
                )
            )

            # Zaunkontrolle morgens 06:30–07:00
            dt3 = datetime.combine(cur, time(6, 30))
            dt4 = datetime.combine(cur, time(7, 0))
            events.append(
                _event(
                    uid=f"fence-{year}-{idx}@teich",
                    dtstart=dt3,
                    dtend=dt4,
                    summary="Zaunkontrolle & Eimercheck",
                    description="Eimer leeren, Tiere sicher umsetzen, Daten notieren.",
                )
            )

            # Patrouille-Window 20:00–23:00 (nur bei Aktivität)
            dt5 = datetime.combine(cur, time(20, 0))
            dt6 = datetime.combine(cur, time(23, 0))
            events.append(
                _event(
                    uid=f"patrol-{year}-{idx}@teich",
                    dtstart=dt5,
                    dtend=dt6,
                    summary="Nacht-Patrouille (nur bei Aktivität)",
                    description="Nur aktiv, wenn Wettercheck -> Zugwahrscheinlichkeit hoch.",
                )
            )

            cur += timedelta(days=1)

        ics = "\n".join(
            [
                "BEGIN:VCALENDAR",
                "VERSION:2.0",
                "PRODID:-//Teich//Froschgruppe//DE",
                *events,
                "END:VCALENDAR",
                "",
            ]
        )

        out_path = os.path.join(ARTIFACT_DIR, f"migration_{region}_{year}.ics".replace(" ", "_"))
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(ics)

        return f"✅ ICS erstellt: {out_path}\n\nHinweis: Die Aktivierung 'Patrouille' erfolgt operativ nach Wettercheck."
