#!/usr/bin/env python
import sys
import warnings
from datetime import datetime

from latest_froschgruppe.crew import LatestFroschgruppe

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")


def run_manager(
    user_prompt: str,
    country: str = "DE",
    region: str = "Deutschland",
    species: str = "Rana temporaria",
    year: int | None = None,
    year_from: int | None = None,
    year_to: int | None = None,
    hourly_rate: float = 12.0,
    monthly_cap: float = 450.0,
):
    """
    Main entrypoint für Gradio / Hugging Face.
    Diese Inputs matchen deine tasks.yaml Platzhalter.
    """
    y = year or datetime.now().year
    inputs = {
        "user_prompt": user_prompt,
        "country": country,
        "region": region,
        "species": species,
        "year": str(y),
        "year_from": str(year_from or y),
        "year_to": str(year_to or y),
        "hourly_rate": str(hourly_rate),
        "monthly_cap": str(monthly_cap),
    }
    return LatestFroschgruppe().crew().kickoff(inputs=inputs)


def run():
    """
    Run the crew locally (quick test).
    """
    # Default-Test: Froschrettung statt "AI LLMs"
    inputs = {
        "user_prompt": "Plane eine Woche Froschrettung inklusive Hotspots, Kalender und Minijob-Budget.",
        "country": "DE",
        "region": "Deutschland",
        "species": "Rana temporaria",
        "year": str(datetime.now().year),
        "year_from": "2020",
        "year_to": str(datetime.now().year),
        "hourly_rate": "12",
        "monthly_cap": "450",
    }

    try:
        return LatestFroschgruppe().crew().kickoff(inputs=inputs)
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")


def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {
        "user_prompt": "Training run",
        "country": "DE",
        "region": "Deutschland",
        "species": "Rana temporaria",
        "year": str(datetime.now().year),
        "year_from": "2020",
        "year_to": str(datetime.now().year),
        "hourly_rate": "12",
        "monthly_cap": "450",
    }
    try:
        LatestFroschgruppe().crew().train(
            n_iterations=int(sys.argv[1]),
            filename=sys.argv[2],
            inputs=inputs
        )
    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")


def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        LatestFroschgruppe().crew().replay(task_id=sys.argv[1])
    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")


def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {
        "user_prompt": "Test run",
        "country": "DE",
        "region": "Deutschland",
        "species": "Rana temporaria",
        "year": str(datetime.now().year),
        "year_from": "2020",
        "year_to": str(datetime.now().year),
        "hourly_rate": "12",
        "monthly_cap": "450",
    }

    try:
        LatestFroschgruppe().crew().test(
            n_iterations=int(sys.argv[1]),
            eval_llm=sys.argv[2],
            inputs=inputs
        )
    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")


def run_with_trigger():
    """
    Run the crew with trigger payload.
    """
    import json

    if len(sys.argv) < 2:
        raise Exception("No trigger payload provided. Please provide JSON payload as argument.")

    try:
        trigger_payload = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        raise Exception("Invalid JSON payload provided as argument")

    inputs = {
        "crewai_trigger_payload": trigger_payload,
        # sichere Defaults, falls Trigger nichts liefert:
        "user_prompt": trigger_payload.get("user_prompt", ""),
        "country": trigger_payload.get("country", "DE"),
        "region": trigger_payload.get("region", "Deutschland"),
        "species": trigger_payload.get("species", "Rana temporaria"),
        "year": str(trigger_payload.get("year", datetime.now().year)),
        "year_from": str(trigger_payload.get("year_from", 2020)),
        "year_to": str(trigger_payload.get("year_to", datetime.now().year)),
        "hourly_rate": str(trigger_payload.get("hourly_rate", 12)),
        "monthly_cap": str(trigger_payload.get("monthly_cap", 450)),
    }

    try:
        return LatestFroschgruppe().crew().kickoff(inputs=inputs)
    except Exception as e:
        raise Exception(f"An error occurred while running the crew with trigger: {e}")
