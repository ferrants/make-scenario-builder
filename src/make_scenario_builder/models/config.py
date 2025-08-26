"""Configuration models for make scenario builder."""

from dataclasses import dataclass
from typing import Dict, List, Optional, Any, Union
import yaml


@dataclass
class MakeInstance:
    """Configuration for a Make.com instance."""

    url: str
    api_key_env: str
    name: Optional[str] = None
    team_id: Optional[int] = None
    organization_id: Optional[int] = None


@dataclass
class ScenarioReference:
    """Reference to a scenario file."""

    name: str
    file: str
    description: Optional[str] = None


@dataclass
class TemplateScenario:
    """Template scenario with parameters."""

    name: str
    template: str
    parameters: Dict[str, Any]
    description: Optional[str] = None


@dataclass
class BlueprintReference:
    """Reference to a blueprint file."""

    name: str
    file: str
    scenario_id: int
    description: Optional[str] = None


@dataclass
class TemplateBlueprint:
    """Template blueprint with parameters."""

    name: str
    template: str
    scenario_id: int
    parameters: Dict[str, Any]
    description: Optional[str] = None


@dataclass
class AIAgentReference:
    """Reference to an AI agent file."""

    name: str
    file: str
    team_id: int
    description: Optional[str] = None


@dataclass
class TemplateAIAgent:
    """Template AI agent with parameters."""

    name: str
    template: str
    team_id: int
    parameters: Dict[str, Any]
    description: Optional[str] = None


@dataclass
class AgentReference:
    """Reference to an agent file."""

    name: str
    file: str
    organization_id: int
    description: Optional[str] = None


@dataclass
class TemplateAgent:
    """Template agent with parameters."""

    name: str
    template: str
    organization_id: int
    parameters: Dict[str, Any]
    description: Optional[str] = None


@dataclass
class ToolReference:
    """Reference to a tool configuration file."""

    name: str
    file: str
    scenario_id: int
    description: Optional[str] = None


@dataclass
class TemplateTool:
    """Template tool with parameters."""

    name: str
    template: str
    scenario_id: int
    parameters: Dict[str, Any]
    description: Optional[str] = None


@dataclass
class BuildConfig:
    """Main configuration for the make scenario builder."""

    make_instance: MakeInstance
    scenarios: List[Union[ScenarioReference, TemplateScenario]]
    blueprints: Optional[List[Union[BlueprintReference, TemplateBlueprint]]] = None
    ai_agents: Optional[List[Union[AIAgentReference, TemplateAIAgent]]] = None
    agents: Optional[List[Union[AgentReference, TemplateAgent]]] = None
    tools: Optional[List[Union[ToolReference, TemplateTool]]] = None
    output_dir: str = "built_resources"
    pulled_dir: str = "pulled_resources"

    @classmethod
    def from_yaml(cls, yaml_path: str) -> "BuildConfig":
        """Load configuration from a YAML file.

        Args:
            yaml_path: Path to the YAML configuration file

        Returns:
            BuildConfig instance
        """
        with open(yaml_path, "r") as f:
            data = yaml.safe_load(f)

        # Parse make instance
        make_data = data["make_instance"]
        make_instance = MakeInstance(
            url=make_data["url"],
            api_key_env=make_data["api_key_env"],
            name=make_data.get("name"),
            team_id=make_data.get("team_id"),
            organization_id=make_data.get("organization_id"),
        )

        # Parse scenarios
        scenarios = []
        if data.get("scenarios") is not None:
            for scenario_data in data["scenarios"]:
                if "file" in scenario_data:
                    scenarios.append(
                        ScenarioReference(
                            name=scenario_data["name"],
                            file=scenario_data["file"],
                            description=scenario_data.get("description"),
                        )
                    )
                elif "template" in scenario_data:
                    scenarios.append(
                        TemplateScenario(
                            name=scenario_data["name"],
                            template=scenario_data["template"],
                            parameters=scenario_data.get("parameters", {}),
                            description=scenario_data.get("description"),
                        )
                    )

        # Parse blueprints
        blueprints = []
        if data.get("blueprints") is not None:
            for blueprint_data in data["blueprints"]:
                if "file" in blueprint_data:
                    blueprints.append(
                        BlueprintReference(
                            name=blueprint_data["name"],
                            file=blueprint_data["file"],
                            scenario_id=blueprint_data["scenario_id"],
                            description=blueprint_data.get("description"),
                        )
                    )
                elif "template" in blueprint_data:
                    blueprints.append(
                        TemplateBlueprint(
                            name=blueprint_data["name"],
                            template=blueprint_data["template"],
                            scenario_id=blueprint_data["scenario_id"],
                            parameters=blueprint_data.get("parameters", {}),
                            description=blueprint_data.get("description"),
                        )
                    )

        # Parse AI agents
        ai_agents = []
        if data.get("ai_agents") is not None:
            for ai_agent_data in data["ai_agents"]:
                if "file" in ai_agent_data:
                    ai_agents.append(
                        AIAgentReference(
                            name=ai_agent_data["name"],
                            file=ai_agent_data["file"],
                            team_id=ai_agent_data["team_id"],
                            description=ai_agent_data.get("description"),
                        )
                    )
                elif "template" in ai_agent_data:
                    ai_agents.append(
                        TemplateAIAgent(
                            name=ai_agent_data["name"],
                            template=ai_agent_data["template"],
                            team_id=ai_agent_data["team_id"],
                            parameters=ai_agent_data.get("parameters", {}),
                            description=ai_agent_data.get("description"),
                        )
                    )

        # Parse agents
        agents = []
        if data.get("agents") is not None:
            for agent_data in data["agents"]:
                if "file" in agent_data:
                    agents.append(
                        AgentReference(
                            name=agent_data["name"],
                            file=agent_data["file"],
                            organization_id=agent_data["organization_id"],
                            description=agent_data.get("description"),
                        )
                    )
                elif "template" in agent_data:
                    agents.append(
                        TemplateAgent(
                            name=agent_data["name"],
                            template=agent_data["template"],
                            organization_id=agent_data["organization_id"],
                            parameters=agent_data.get("parameters", {}),
                            description=agent_data.get("description"),
                        )
                    )

        # Parse tools
        tools = []
        if data.get("tools") is not None:
            for tool_data in data["tools"]:
                if "file" in tool_data:
                    tools.append(
                        ToolReference(
                            name=tool_data["name"],
                            file=tool_data["file"],
                            scenario_id=tool_data["scenario_id"],
                            description=tool_data.get("description"),
                        )
                    )
                elif "template" in tool_data:
                    tools.append(
                        TemplateTool(
                            name=tool_data["name"],
                            template=tool_data["template"],
                            scenario_id=tool_data["scenario_id"],
                            parameters=tool_data.get("parameters", {}),
                            description=tool_data.get("description"),
                        )
                    )

        return cls(
            make_instance=make_instance,
            scenarios=scenarios,
            blueprints=blueprints if data.get("blueprints") is not None else None,
            ai_agents=ai_agents if data.get("ai_agents") is not None else None,
            agents=agents if data.get("agents") is not None else None,
            tools=tools if data.get("tools") is not None else None,
            output_dir=data.get("output_dir", "built_resources"),
            pulled_dir=data.get("pulled_dir", "pulled_resources"),
        )