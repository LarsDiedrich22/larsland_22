from crewai import Agent, Crew, Process
from crewai.project import CrewBase, agent, crew

from .tools import (
    GBIFOccurrenceTool,
    RoadkillGBIFTool,
    OrganizerTool,
    PayrollTool,
    CalendarTool,
)

@CrewBase
class LatestFroschgruppe():
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def wissenschaft_umwelt_tiere(self) -> Agent:
        return Agent(
            config=self.agents_config["wissenschaft_umwelt_tiere"],
            tools=[GBIFOccurrenceTool(), RoadkillGBIFTool()],
        )

    @agent
    def recht_und_politik(self) -> Agent:
        return Agent(
            config=self.agents_config["recht_und_politik"],
            tools=[],
        )

    @agent
    def finanzen_partnerschaften(self) -> Agent:
        return Agent(
            config=self.agents_config["finanzen_partnerschaften"],
            tools=[PayrollTool()],
        )

    @agent
    def marketing_oeffentlichkeit_medien(self) -> Agent:
        return Agent(
            config=self.agents_config["marketing_oeffentlichkeit_medien"],
            tools=[],
        )

    @agent
    def aktivismus_team_organisation(self) -> Agent:
        return Agent(
            config=self.agents_config["aktivismus_team_organisation"],
            tools=[OrganizerTool(), CalendarTool()],
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
