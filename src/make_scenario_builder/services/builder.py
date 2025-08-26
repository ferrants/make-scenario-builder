"""Scenario builder service for processing and building Make.com scenarios."""

import json
import os
from typing import Dict, List, Any, Optional
from jinja2 import Environment, FileSystemLoader, Template

from ..models.config import BuildConfig, ScenarioReference, TemplateScenario
from .secrets import SecretsService


class ScenarioBuilder:
    """Service for building Make.com scenarios from configuration."""

    def __init__(self, config: BuildConfig, secrets: SecretsService) -> None:
        """Initialize the scenario builder.

        Args:
            config: Build configuration
            secrets: Secrets service for accessing environment variables
        """
        self.config = config
        self.secrets = secrets
        self.jinja_env = Environment(loader=FileSystemLoader("."))

    def build_all(self) -> List[Dict[str, Any]]:
        """Build all scenarios defined in the configuration.

        Returns:
            List of build results with scenario names and output paths
        """
        os.makedirs(self.config.output_dir, exist_ok=True)
        results = []

        for scenario in self.config.scenarios:
            if isinstance(scenario, ScenarioReference):
                result = self._build_scenario_reference(scenario)
            elif isinstance(scenario, TemplateScenario):
                result = self._build_template_scenario(scenario)
            else:
                raise ValueError(f"Unknown scenario type: {type(scenario)}")

            results.append(result)

        return results

    def build_single(self, scenario_name: str) -> Optional[Dict[str, Any]]:
        """Build a single scenario by name.

        Args:
            scenario_name: Name of the scenario to build

        Returns:
            Build result dictionary, or None if scenario not found
        """
        os.makedirs(self.config.output_dir, exist_ok=True)

        # Find the scenario in the configuration
        target_scenario = None
        for scenario in self.config.scenarios:
            if scenario.name == scenario_name:
                target_scenario = scenario
                break

        if target_scenario is None:
            return None

        # Build the specific scenario
        if isinstance(target_scenario, ScenarioReference):
            return self._build_scenario_reference(target_scenario)
        elif isinstance(target_scenario, TemplateScenario):
            return self._build_template_scenario(target_scenario)
        else:
            raise ValueError(f"Unknown scenario type: {type(target_scenario)}")

    def _build_scenario_reference(self, scenario: ScenarioReference) -> Dict[str, Any]:
        """Build a scenario from a direct file reference.

        Args:
            scenario: Scenario reference configuration

        Returns:
            Build result dictionary
        """
        if not os.path.exists(scenario.file):
            raise FileNotFoundError(f"Scenario file not found: {scenario.file}")

        with open(scenario.file, "r") as f:
            scenario_data = json.load(f)

        # Update scenario name if different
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

    def _build_template_scenario(self, scenario: TemplateScenario) -> Dict[str, Any]:
        """Build a scenario from a template with parameters.

        Args:
            scenario: Template scenario configuration

        Returns:
            Build result dictionary
        """
        if not os.path.exists(scenario.template):
            raise FileNotFoundError(f"Template file not found: {scenario.template}")

        # Load template
        template = self.jinja_env.get_template(scenario.template)

        # Prepare template context
        context = {
            "scenario_name": scenario.name,
            "parameters": scenario.parameters,
            "secrets": self._get_secrets_context(),
        }

        # Render template
        rendered_content = template.render(**context)

        # Parse as JSON if template produces JSON, otherwise assume it's already structured
        try:
            scenario_data = json.loads(rendered_content)
        except json.JSONDecodeError:
            # If not JSON, assume it's YAML and convert
            import yaml

            scenario_data = yaml.safe_load(rendered_content)

        # Ensure scenario has the correct name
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

    def _get_secrets_context(self) -> Dict[str, Any]:
        """Get secrets context for template rendering.

        Returns:
            Dictionary of available secrets (non-sensitive ones only)
        """
        # Only expose non-sensitive configuration, not actual secret values
        return {
            "make_url": self.config.make_instance.url,
            "make_name": self.config.make_instance.name or "default",
        }