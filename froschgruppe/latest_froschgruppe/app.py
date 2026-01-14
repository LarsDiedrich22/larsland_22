import os, sys
sys.path.append("src")
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()

assert os.getenv("OPENAI_API_KEY"), "OPENAI_API_KEY fehlt in Space Secrets"
client = OpenAI()

import gradio as gr

# TODO: Passe den Import an deine Crew-Struktur an.
# In vielen CrewAI-Templates gibt es eine run()-Funktion im src/<projekt>/main.py
# Beispiel:
# from src.latest_froschgruppe.main import run as run_crew

def run_crew(user_prompt: str) -> str:
    """
    Hier rufst du deine Crew auf und gibst Text zurück.
    """
    # TODO: ersetze das durch deinen echten Crew-Call:
    # result = run_crew(inputs={"topic": user_prompt})  # oder crew.kickoff(inputs=...)
    # return str(result)
    return f"(Demo) Crew würde jetzt arbeiten an: {user_prompt}"

with gr.Blocks(title="Froschgruppe Crew UI") as demo:
    gr.Markdown("# 🐸 Froschgruppe – CrewAI Interface")
    inp = gr.Textbox(label="Dein Auftrag", placeholder="z.B. Erstelle einen Projektplan für ...", lines=4)
    out = gr.Textbox(label="Antwort", lines=12)
    btn = gr.Button("Start")

    btn.click(fn=run_crew, inputs=inp, outputs=out)

demo = demo.queue()  # wichtig für längere Runs (Long tasks)

demo.launch(
    server_name="0.0.0.0",
    server_port=int(os.getenv("PORT", 7860)),
    share=False
)

