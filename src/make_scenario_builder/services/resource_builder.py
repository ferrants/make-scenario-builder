"""Resource builder service for processing and building Make.com resources."""

import json
import os
from typing import Dict, List, Any, Optional, Union
from jinja2 import Environment, FileSystemLoader, Template

from ..models.config import (
    BuildConfig,
    BlueprintReference, TemplateBlueprint,
    AIAgentReference, TemplateAIAgent,
    AgentReference, TemplateAgent,
    ToolReference, TemplateTool
)
from make_scenario_builder.services.secrets import SecretsService


class ResourceBuilder:
    """Service for building Make.com resources from configuration."""

    def __init__(self, config: BuildConfig, secrets: SecretsService) -> None:
        """Initialize the resource builder.

        Args:
            config: Build configuration
            secrets: Secrets service for accessing environment variables
        """
        self.config = config
        self.secrets = secrets
        self.jinja_env = Environment(loader=FileSystemLoader("."))

    def build_all(self) -> Dict[str, List[Dict[str, Any]]]:
        """Build all resources defined in the configuration.

        Returns:
            Dictionary with resource types as keys and build results as values
        """
        os.makedirs(self.config.output_dir, exist_ok=True)
        results = {
            "scenarios": [],
            "blueprints": [],
            "ai_agents": [],
            "agents": [],
            "tools": []
        }

        # Build scenarios
        for scenario in self.config.scenarios:
            if isinstance(scenario, type(self.config.scenarios[0])):
                result = self._build_scenario(scenario)
                results["scenarios"].append(result)

        # Build blueprints
        if self.config.blueprints:
            for blueprint in self.config.blueprints:
                result = self._build_blueprint(blueprint)
                results["blueprints"].append(result)

        # Build AI agents
        if self.config.ai_agents:
            for ai_agent in self.config.ai_agents:
                result = self._build_ai_agent(ai_agent)
                results["ai_agents"].append(result)

        # Build agents
        if self.config.agents:
            for agent in self.config.agents:
                result = self._build_agent(agent)
                results["agents"].append(result)

        # Build tools
        if self.config.tools:
            for tool in self.config.tools:
                result = self._build_tool(tool)
                results["tools"].append(result)

        return results

    def build_single(self, resource_type: str, resource_name: str) -> Optional[Dict[str, Any]]:
        """Build a single resource by type and name.

        Args:
            resource_type: Type of resource (scenarios, blueprints, ai_agents, agents, tools)
            resource_name: Name of the resource to build

        Returns:
            Build result dictionary, or None if resource not found
        """
        os.makedirs(self.config.output_dir, exist_ok=True)

        if resource_type == "scenarios":
            for scenario in self.config.scenarios:
                if scenario.name == resource_name:
                    return self._build_scenario(scenario)
        elif resource_type == "blueprints" and self.config.blueprints:
            for blueprint in self.config.blueprints:
                if blueprint.name == resource_name:
                    return self._build_blueprint(blueprint)
        elif resource_type == "ai_agents" and self.config.ai_agents:
            for ai_agent in self.config.ai_agents:
                if ai_agent.name == resource_name:
                    return self._build_ai_agent(ai_agent)
        elif resource_type == "agents" and self.config.agents:
            for agent in self.config.agents:
                if agent.name == resource_name:
                    return self._build_agent(agent)
        elif resource_type == "tools" and self.config.tools:
            for tool in self.config.tools:
                if tool.name == resource_name:
                    return self._build_tool(tool)

        return None

    def _build_scenario(self, scenario: Union[Any, Any]) -> Dict[str, Any]:
        """Build a scenario from reference or template."""
        if hasattr(scenario, 'file'):
            return self._build_scenario_reference(scenario)
        else:
            return self._build_template_scenario(scenario)

    def _build_blueprint(self, blueprint: Union[BlueprintReference, TemplateBlueprint]) -> Dict[str, Any]:
        """Build a blueprint from reference or template."""
        if isinstance(blueprint, BlueprintReference):
            return self._build_blueprint_reference(blueprint)
        else:
            return self._build_template_blueprint(blueprint)

    def _build_ai_agent(self, ai_agent: Union[AIAgentReference, TemplateAIAgent]) -> Dict[str, Any]:
        """Build an AI agent from reference or template."""
        if isinstance(ai_agent, AIAgentReference):
            return self._build_ai_agent_reference(ai_agent)
        else:
            return self._build_template_ai_agent(ai_agent)

    def _build_agent(self, agent: Union[AgentReference, TemplateAgent]) -> Dict[str, Any]:
        """Build an agent from reference or template."""
        if isinstance(agent, AgentReference):
            return self._build_agent_reference(agent)
        else:
            return self._build_template_agent(agent)

    def _build_tool(self, tool: Union[ToolReference, TemplateTool]) -> Dict[str, Any]:
        """Build a tool from reference or template."""
        if isinstance(tool, ToolReference):
            return self._build_tool_reference(tool)
        else:
            return self._build_template_tool(tool)

    def _build_scenario_reference(self, scenario: Any) -> Dict[str, Any]:
        """Build a scenario from a direct file reference."""
        if not os.path.exists(scenario.file):
            raise FileNotFoundError(f"Scenario file not found: {scenario.file}")

        with open(scenario.file, "r") as f:
            scenario_data = json.load(f)

        if "name" in scenario_data:
            scenario_data["name"] = scenario.name

        output_path = os.path.join(self.config.output_dir, f"{scenario.name}.json")

        with open(output_path, "w") as f:
            json.dump(scenario_data, f, indent=2)

        return {
            "name": scenario.name,
            "type": "reference",
            "source": scenario.file,
            "output_path": output_path,
        }

    def _build_template_scenario(self, scenario: Any) -> Dict[str, Any]:
        """Build a scenario from a template with parameters."""
        if not os.path.exists(scenario.template):
            raise FileNotFoundError(f"Template file not found: {scenario.template}")

        template = self.jinja_env.get_template(scenario.template)
        context = {
            "scenario_name": scenario.name,
            "parameters": scenario.parameters,
            "secrets": self._get_secrets_context(),
        }

        rendered_content = template.render(**context)

        try:
            scenario_data = json.loads(rendered_content)
        except json.JSONDecodeError:
            import yaml
            scenario_data = yaml.safe_load(rendered_content)

        if isinstance(scenario_data, dict) and "name" not in scenario_data:
            scenario_data["name"] = scenario.name

        output_path = os.path.join(self.config.output_dir, f"{scenario.name}.json")

        with open(output_path, "w") as f:
            json.dump(scenario_data, f, indent=2)

        return {
            "name": scenario.name,
            "type": "template",
            "source": scenario.template,
            "output_path": output_path,
            "parameters": scenario.parameters,
        }

    def _build_blueprint_reference(self, blueprint: BlueprintReference) -> Dict[str, Any]:
        """Build a blueprint from a direct file reference."""
        if not os.path.exists(blueprint.file):
            raise FileNotFoundError(f"Blueprint file not found: {blueprint.file}")

        with open(blueprint.file, "r") as f:
            blueprint_data = json.load(f)

        output_path = os.path.join(self.config.output_dir, f"{blueprint.name}.json")

        with open(output_path, "w") as f:
            json.dump(blueprint_data, f, indent=2)

        return {
            "name": blueprint.name,
            "type": "reference",
            "source": blueprint.file,
            "output_path": output_path,
            "scenario_id": blueprint.scenario_id,
        }

    def _build_template_blueprint(self, blueprint: TemplateBlueprint) -> Dict[str, Any]:
        """Build a blueprint from a template with parameters."""
        if not os.path.exists(blueprint.template):
            raise FileNotFoundError(f"Template file not found: {blueprint.template}")

        template = self.jinja_env.get_template(blueprint.template)
        context = {
            "blueprint_name": blueprint.name,
            "scenario_id": blueprint.scenario_id,
            "parameters": blueprint.parameters,
            "secrets": self._get_secrets_context(),
        }

        rendered_content = template.render(**context)

        try:
            blueprint_data = json.loads(rendered_content)
        except json.JSONDecodeError:
            import yaml
            blueprint_data = yaml.safe_load(rendered_content)

        output_path = os.path.join(self.config.output_dir, f"{blueprint.name}.json")

        with open(output_path, "w") as f:
            json.dump(blueprint_data, f, indent=2)

        return {
            "name": blueprint.name,
            "type": "template",
            "source": blueprint.template,
            "output_path": output_path,
            "scenario_id": blueprint.scenario_id,
            "parameters": blueprint.parameters,
        }

    def _build_ai_agent_reference(self, ai_agent: AIAgentReference) -> Dict[str, Any]:
        """Build an AI agent from a direct file reference."""
        if not os.path.exists(ai_agent.file):
            raise FileNotFoundError(f"AI agent file not found: {ai_agent.file}")

        with open(ai_agent.file, "r") as f:
            ai_agent_data = json.load(f)

        if "name" in ai_agent_data:
            ai_agent_data["name"] = ai_agent.name
        if "teamId" in ai_agent_data:
            ai_agent_data["teamId"] = ai_agent.team_id

        output_path = os.path.join(self.config.output_dir, f"{ai_agent.name}.json")

        with open(output_path, "w") as f:
            json.dump(ai_agent_data, f, indent=2)

        return {
            "name": ai_agent.name,
            "type": "reference",
            "source": ai_agent.file,
            "output_path": output_path,
            "team_id": ai_agent.team_id,
        }

    def _build_template_ai_agent(self, ai_agent: TemplateAIAgent) -> Dict[str, Any]:
        """Build an AI agent from a template with parameters."""
        if not os.path.exists(ai_agent.template):
            raise FileNotFoundError(f"Template file not found: {ai_agent.template}")

        template = self.jinja_env.get_template(ai_agent.template)
        context = {
            "ai_agent_name": ai_agent.name,
            "team_id": ai_agent.team_id,
            "parameters": ai_agent.parameters,
            "secrets": self._get_secrets_context(),
        }

        rendered_content = template.render(**context)

        try:
            ai_agent_data = json.loads(rendered_content)
        except json.JSONDecodeError:
            import yaml
            ai_agent_data = yaml.safe_load(rendered_content)

        if isinstance(ai_agent_data, dict):
            if "name" not in ai_agent_data:
                ai_agent_data["name"] = ai_agent.name
            if "teamId" not in ai_agent_data:
                ai_agent_data["teamId"] = ai_agent.team_id

        output_path = os.path.join(self.config.output_dir, f"{ai_agent.name}.json")

        with open(output_path, "w") as f:
            json.dump(ai_agent_data, f, indent=2)

        return {
            "name": ai_agent.name,
            "type": "template",
            "source": ai_agent.template,
            "output_path": output_path,
            "team_id": ai_agent.team_id,
            "parameters": ai_agent.parameters,
        }

    def _build_agent_reference(self, agent: AgentReference) -> Dict[str, Any]:
        """Build an agent from a direct file reference."""
        if not os.path.exists(agent.file):
            raise FileNotFoundError(f"Agent file not found: {agent.file}")

        with open(agent.file, "r") as f:
            agent_data = json.load(f)

        if "name" in agent_data:
            agent_data["name"] = agent.name

        output_path = os.path.join(self.config.output_dir, f"{agent.name}.json")

        with open(output_path, "w") as f:
            json.dump(agent_data, f, indent=2)

        return {
            "name": agent.name,
            "type": "reference",
            "source": agent.file,
            "output_path": output_path,
            "organization_id": agent.organization_id,
        }

    def _build_template_agent(self, agent: TemplateAgent) -> Dict[str, Any]:
        """Build an agent from a template with parameters."""
        if not os.path.exists(agent.template):
            raise FileNotFoundError(f"Template file not found: {agent.template}")

        template = self.jinja_env.get_template(agent.template)
        context = {
            "agent_name": agent.name,
            "organization_id": agent.organization_id,
            "parameters": agent.parameters,
            "secrets": self._get_secrets_context(),
        }

        rendered_content = template.render(**context)

        try:
            agent_data = json.loads(rendered_content)
        except json.JSONDecodeError:
            import yaml
            agent_data = yaml.safe_load(rendered_content)

        if isinstance(agent_data, dict) and "name" not in agent_data:
            agent_data["name"] = agent.name

        output_path = os.path.join(self.config.output_dir, f"{agent.name}.json")

        with open(output_path, "w") as f:
            json.dump(agent_data, f, indent=2)

        return {
            "name": agent.name,
            "type": "template",
            "source": agent.template,
            "output_path": output_path,
            "organization_id": agent.organization_id,
            "parameters": agent.parameters,
        }

    def _build_tool_reference(self, tool: ToolReference) -> Dict[str, Any]:
        """Build a tool from a direct file reference."""
        if not os.path.exists(tool.file):
            raise FileNotFoundError(f"Tool file not found: {tool.file}")

        with open(tool.file, "r") as f:
            tool_data = json.load(f)

        output_path = os.path.join(self.config.output_dir, f"{tool.name}.json")

        with open(output_path, "w") as f:
            json.dump(tool_data, f, indent=2)

        return {
            "name": tool.name,
            "type": "reference",
            "source": tool.file,
            "output_path": output_path,
            "scenario_id": tool.scenario_id,
        }

    def _build_template_tool(self, tool: TemplateTool) -> Dict[str, Any]:
        """Build a tool from a template with parameters."""
        if not os.path.exists(tool.template):
            raise FileNotFoundError(f"Template file not found: {tool.template}")

        template = self.jinja_env.get_template(tool.template)
        context = {
            "tool_name": tool.name,
            "scenario_id": tool.scenario_id,
            "parameters": tool.parameters,
            "secrets": self._get_secrets_context(),
        }

        rendered_content = template.render(**context)

        try:
            tool_data = json.loads(rendered_content)
        except json.JSONDecodeError:
            import yaml
            tool_data = yaml.safe_load(rendered_content)

        output_path = os.path.join(self.config.output_dir, f"{tool.name}.json")

        with open(output_path, "w") as f:
            json.dump(tool_data, f, indent=2)

        return {
            "name": tool.name,
            "type": "template",
            "source": tool.template,
            "output_path": output_path,
            "scenario_id": tool.scenario_id,
            "parameters": tool.parameters,
        }

    def _get_secrets_context(self) -> Dict[str, Any]:
        """Get secrets context for template rendering."""
        return {
            "make_url": self.config.make_instance.url,
            "make_name": self.config.make_instance.name or "default",
        }