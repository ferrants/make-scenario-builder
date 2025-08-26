"""Extended CLI interface for Make Scenario Builder with support for all resource types."""

import click
import json
import os
from typing import Optional

from .models.config import BuildConfig
from .services.secrets import SecretsService
from .services.resource_builder import ResourceBuilder
from .services.make_client import MakeClient
from .services.blueprint_client import BlueprintClient
from .services.ai_agent_client import AIAgentClient
from .services.agent_client import AgentClient
from .services.tool_client import ToolClient
from .services.comparator import ScenarioComparator


@click.group()
@click.version_option()
def cli() -> None:
    """Make Scenario Builder - Build, manage, and deploy Make.com resources."""
    pass


# Scenario commands
@cli.group()
def scenarios():
    """Manage Make.com scenarios."""
    pass


@scenarios.command()
@click.argument("config_file", type=click.Path(exists=True))
@click.option("--env-file", "-e", help="Path to .env file", default=".env")
@click.option(
    "--scenario",
    "-s",
    help="Build only a specific scenario by name",
)
def build_scenarios(config_file: str, env_file: str, scenario: Optional[str]) -> None:
    """Build all scenarios defined in the config file."""
    try:
        config = BuildConfig.from_yaml(config_file)
        secrets = SecretsService(env_file)
        builder = ResourceBuilder(config, secrets)

        if scenario:
            click.echo(f"Building scenario: {scenario}")
            result = builder.build_single("scenarios", scenario)
            if result is None:
                click.echo(f"Error: Scenario '{scenario}' not found in configuration.", err=True)
                raise click.Abort()
            click.echo(f"  ✓ {result['name']} -> {result['output_path']}")
        else:
            click.echo(f"Building scenarios from {config_file}...")
            results = builder.build_all()
            click.echo(f"Successfully built {len(results['scenarios'])} scenarios:")
            for result in results["scenarios"]:
                click.echo(f"  ✓ {result['name']} -> {result['output_path']}")

    except Exception as e:
        click.echo(f"Error building scenarios: {e}", err=True)
        raise click.Abort()


@scenarios.command()
@click.argument("config_file", type=click.Path(exists=True))
@click.option("--env-file", "-e", help="Path to .env file", default=".env")
@click.option(
    "--scenario",
    "-s",
    help="Pull only a specific scenario by name",
)
@click.option(
    "--team-id",
    "-t",
    type=int,
    help="Team ID to filter scenarios",
)
def pull_scenarios(config_file: str, env_file: str, scenario: Optional[str], team_id: Optional[int]) -> None:
    """Pull scenarios from the Make.com instance."""
    try:
        config = BuildConfig.from_yaml(config_file)
        secrets = SecretsService(env_file)

        api_key = secrets.get_required_secret(config.make_instance.api_key_env)
        client = MakeClient(config.make_instance.url, api_key)

        # Use configured team_id/organization_id if not provided via CLI
        if team_id is None:
            if config.make_instance.team_id is not None:
                team_id = config.make_instance.team_id
            elif config.make_instance.organization_id is not None:
                # For organization_id, we need to modify the API call
                # For now, we'll use team_id approach and note this limitation
                click.echo("Warning: organization_id is configured but not yet supported in CLI. Using team_id instead.", err=True)

        # Check if we have a team_id or organization_id for the API call
        if team_id is None and config.make_instance.organization_id is None:
            click.echo("Error: No team_id or organization_id configured.", err=True)
            click.echo("Please add team_id or organization_id to your config.yaml file.", err=True)
            click.echo("Example:", err=True)
            click.echo("  make_instance:", err=True)
            click.echo("    team_id: 12345  # Your Make.com team ID", err=True)
            raise click.Abort()

        os.makedirs(config.pulled_dir, exist_ok=True)

        if scenario:
            click.echo(f"Pulling scenario: {scenario}")
            scenario_data = client.get_scenario_by_name(scenario, team_id)
            if scenario_data is None:
                click.echo(f"Error: Scenario '{scenario}' not found on Make.com instance.", err=True)
                raise click.Abort()
            output_path = os.path.join(config.pulled_dir, f"{scenario_data['name']}.json")
            client.save_scenario(scenario_data, output_path)
            click.echo(f"  ✓ {scenario_data['name']} -> {output_path}")
        else:
            click.echo(f"Pulling scenarios from {config.make_instance.url}...")
            scenarios_data = client.get_all_scenarios(team_id)
            for scenario_data in scenarios_data:
                output_path = os.path.join(config.pulled_dir, f"{scenario_data['name']}.json")
                client.save_scenario(scenario_data, output_path)
                click.echo(f"  ✓ {scenario_data['name']} -> {output_path}")
            click.echo(f"Successfully pulled {len(scenarios_data)} scenarios")

    except Exception as e:
        click.echo(f"Error pulling scenarios: {e}", err=True)
        raise click.Abort()


# Blueprint commands
@cli.group()
def blueprints():
    """Manage Make.com scenario blueprints."""
    pass


@blueprints.command()
@click.argument("config_file", type=click.Path(exists=True))
@click.option("--env-file", "-e", help="Path to .env file", default=".env")
@click.option(
    "--blueprint",
    "-b",
    help="Build only a specific blueprint by name",
)
def build_blueprints(config_file: str, env_file: str, blueprint: Optional[str]) -> None:
    """Build all blueprints defined in the config file."""
    try:
        config = BuildConfig.from_yaml(config_file)
        secrets = SecretsService(env_file)
        builder = ResourceBuilder(config, secrets)

        if blueprint:
            click.echo(f"Building blueprint: {blueprint}")
            result = builder.build_single("blueprints", blueprint)
            if result is None:
                click.echo(f"Error: Blueprint '{blueprint}' not found in configuration.", err=True)
                raise click.Abort()
            click.echo(f"  ✓ {result['name']} -> {result['output_path']}")
        else:
            click.echo(f"Building blueprints from {config_file}...")
            results = builder.build_all()
            click.echo(f"Successfully built {len(results['blueprints'])} blueprints:")
            for result in results["blueprints"]:
                click.echo(f"  ✓ {result['name']} -> {result['output_path']}")

    except Exception as e:
        click.echo(f"Error building blueprints: {e}", err=True)
        raise click.Abort()


@blueprints.command()
@click.argument("config_file", type=click.Path(exists=True))
@click.option("--env-file", "-e", help="Path to .env file", default=".env")
@click.option(
    "--scenario-id",
    "-s",
    type=int,
    required=True,
    help="Scenario ID to pull blueprint from",
)
@click.option(
    "--blueprint-id",
    "-b",
    type=int,
    help="Specific blueprint version ID",
)
@click.option(
    "--draft",
    is_flag=True,
    help="Pull draft version",
)
def pull_blueprints(config_file: str, env_file: str, scenario_id: int, blueprint_id: Optional[int], draft: bool) -> None:
    """Pull blueprint from the Make.com instance."""
    try:
        config = BuildConfig.from_yaml(config_file)
        secrets = SecretsService(env_file)

        api_key = secrets.get_required_secret(config.make_instance.api_key_env)
        client = BlueprintClient(config.make_instance.url, api_key)

        os.makedirs(config.pulled_dir, exist_ok=True)

        click.echo(f"Pulling blueprint for scenario {scenario_id}...")
        blueprint_data = client.get_blueprint(scenario_id, blueprint_id, draft)
        output_path = os.path.join(config.pulled_dir, f"blueprint_{scenario_id}.json")
        client.save_blueprint(blueprint_data, output_path)
        click.echo(f"  ✓ Blueprint -> {output_path}")

    except Exception as e:
        click.echo(f"Error pulling blueprint: {e}", err=True)
        raise click.Abort()


# AI Agent commands
@cli.group()
def ai_agents():
    """Manage Make.com AI agents (beta)."""
    pass


@ai_agents.command()
@click.argument("config_file", type=click.Path(exists=True))
@click.option("--env-file", "-e", help="Path to .env file", default=".env")
@click.option(
    "--ai-agent",
    "-a",
    help="Build only a specific AI agent by name",
)
def build_ai_agents(config_file: str, env_file: str, ai_agent: Optional[str]) -> None:
    """Build all AI agents defined in the config file."""
    try:
        config = BuildConfig.from_yaml(config_file)
        secrets = SecretsService(env_file)
        builder = ResourceBuilder(config, secrets)

        if ai_agent:
            click.echo(f"Building AI agent: {ai_agent}")
            result = builder.build_single("ai_agents", ai_agent)
            if result is None:
                click.echo(f"Error: AI agent '{ai_agent}' not found in configuration.", err=True)
                raise click.Abort()
            click.echo(f"  ✓ {result['name']} -> {result['output_path']}")
        else:
            click.echo(f"Building AI agents from {config_file}...")
            results = builder.build_all()
            click.echo(f"Successfully built {len(results['ai_agents'])} AI agents:")
            for result in results["ai_agents"]:
                click.echo(f"  ✓ {result['name']} -> {result['output_path']}")

    except Exception as e:
        click.echo(f"Error building AI agents: {e}", err=True)
        raise click.Abort()


@ai_agents.command()
@click.argument("config_file", type=click.Path(exists=True))
@click.option("--env-file", "-e", help="Path to .env file", default=".env")
@click.option(
    "--team-id",
    "-t",
    type=int,
    help="Team ID to pull AI agents from (defaults to config)",
)
@click.option(
    "--ai-agent",
    "-a",
    help="Pull only a specific AI agent by name",
)
def pull_ai_agents(config_file: str, env_file: str, team_id: Optional[int], ai_agent: Optional[str]) -> None:
    """Pull AI agents from the Make.com instance."""
    try:
        config = BuildConfig.from_yaml(config_file)
        secrets = SecretsService(env_file)

        api_key = secrets.get_required_secret(config.make_instance.api_key_env)
        client = AIAgentClient(config.make_instance.url, api_key)

        # Use configured team_id if not provided via CLI
        if team_id is None:
            if config.make_instance.team_id is not None:
                team_id = config.make_instance.team_id
            else:
                click.echo("Error: No team_id configured.", err=True)
                click.echo("Please add team_id to your config.yaml file or use --team-id option.", err=True)
                raise click.Abort()

        os.makedirs(config.pulled_dir, exist_ok=True)

        if ai_agent:
            click.echo(f"Pulling AI agent: {ai_agent}")
            ai_agent_data = client.get_agent(ai_agent, team_id)
            output_path = os.path.join(config.pulled_dir, f"{ai_agent_data['name']}.json")
            client.save_agent(ai_agent_data, output_path)
            click.echo(f"  ✓ {ai_agent_data['name']} -> {output_path}")
        else:
            click.echo(f"Pulling AI agents from {config.make_instance.url}...")
            ai_agents_data = client.get_agents(team_id)
            for ai_agent_data in ai_agents_data:
                output_path = os.path.join(config.pulled_dir, f"{ai_agent_data['name']}.json")
                client.save_agent(ai_agent_data, output_path)
                click.echo(f"  ✓ {ai_agent_data['name']} -> {output_path}")
            click.echo(f"Successfully pulled {len(ai_agents_data)} AI agents")

    except Exception as e:
        click.echo(f"Error pulling AI agents: {e}", err=True)
        raise click.Abort()


# Agent commands
@cli.group()
def agents():
    """Manage Make.com agents."""
    pass


@agents.command()
@click.argument("config_file", type=click.Path(exists=True))
@click.option("--env-file", "-e", help="Path to .env file", default=".env")
@click.option(
    "--agent",
    "-a",
    help="Build only a specific agent by name",
)
def build_agents(config_file: str, env_file: str, agent: Optional[str]) -> None:
    """Build all agents defined in the config file."""
    try:
        config = BuildConfig.from_yaml(config_file)
        secrets = SecretsService(env_file)
        builder = ResourceBuilder(config, secrets)

        if agent:
            click.echo(f"Building agent: {agent}")
            result = builder.build_single("agents", agent)
            if result is None:
                click.echo(f"Error: Agent '{agent}' not found in configuration.", err=True)
                raise click.Abort()
            click.echo(f"  ✓ {result['name']} -> {result['output_path']}")
        else:
            click.echo(f"Building agents from {config_file}...")
            results = builder.build_all()
            click.echo(f"Successfully built {len(results['agents'])} agents:")
            for result in results["agents"]:
                click.echo(f"  ✓ {result['name']} -> {result['output_path']}")

    except Exception as e:
        click.echo(f"Error building agents: {e}", err=True)
        raise click.Abort()


@agents.command()
@click.argument("config_file", type=click.Path(exists=True))
@click.option("--env-file", "-e", help="Path to .env file", default=".env")
@click.option(
    "--organization-id",
    "-o",
    type=int,
    required=True,
    help="Organization ID to pull agents from",
)
@click.option(
    "--agent",
    "-a",
    help="Pull only a specific agent by name",
)
def pull(config_file: str, env_file: str, organization_id: int, agent: Optional[str]) -> None:
    """Pull agents from the Make.com instance."""
    try:
        config = BuildConfig.from_yaml(config_file)
        secrets = SecretsService(env_file)

        api_key = secrets.get_required_secret(config.make_instance.api_key_env)
        client = AgentClient(config.make_instance.url, api_key)

        os.makedirs(config.pulled_dir, exist_ok=True)

        if agent:
            click.echo(f"Pulling agent: {agent}")
            agent_data = client.get_agent(agent, organization_id)
            output_path = os.path.join(config.pulled_dir, f"{agent_data['name']}.json")
            client.save_agent(agent_data, output_path)
            click.echo(f"  ✓ {agent_data['name']} -> {output_path}")
        else:
            click.echo(f"Pulling agents from {config.make_instance.url}...")
            agents_data = client.get_agents(organization_id)
            for agent_data in agents_data:
                output_path = os.path.join(config.pulled_dir, f"{agent_data['name']}.json")
                client.save_agent(agent_data, output_path)
                click.echo(f"  ✓ {agent_data['name']} -> {output_path}")
            click.echo(f"Successfully pulled {len(agents_data)} agents")

    except Exception as e:
        click.echo(f"Error pulling agents: {e}", err=True)
        raise click.Abort()


# Tool commands
@cli.group()
def tools():
    """Manage Make.com scenario tools."""
    pass


@tools.command()
@click.argument("config_file", type=click.Path(exists=True))
@click.option("--env-file", "-e", help="Path to .env file", default=".env")
@click.option(
    "--tool",
    "-t",
    help="Build only a specific tool by name",
)
def build(config_file: str, env_file: str, tool: Optional[str]) -> None:
    """Build all tools defined in the config file."""
    try:
        config = BuildConfig.from_yaml(config_file)
        secrets = SecretsService(env_file)
        builder = ResourceBuilder(config, secrets)

        if tool:
            click.echo(f"Building tool: {tool}")
            result = builder.build_single("tools", tool)
            if result is None:
                click.echo(f"Error: Tool '{tool}' not found in configuration.", err=True)
                raise click.Abort()
            click.echo(f"  ✓ {result['name']} -> {result['output_path']}")
        else:
            click.echo(f"Building tools from {config_file}...")
            results = builder.build_all()
            click.echo(f"Successfully built {len(results['tools'])} tools:")
            for result in results["tools"]:
                click.echo(f"  ✓ {result['name']} -> {result['output_path']}")

    except Exception as e:
        click.echo(f"Error building tools: {e}", err=True)
        raise click.Abort()


# Compare command
@cli.command()
@click.argument("config_file", type=click.Path(exists=True))
@click.option(
    "--format",
    "-f",
    type=click.Choice(["table", "json"]),
    default="table",
    help="Output format",
)
@click.option(
    "--resource",
    "-r",
    type=click.Choice(["scenarios", "blueprints", "ai_agents", "agents", "tools"]),
    default="scenarios",
    help="Resource type to compare",
)
@click.option(
    "--name",
    "-n",
    help="Compare only a specific resource by name",
)
def compare(config_file: str, format: str, resource: str, name: Optional[str]) -> None:
    """Compare built resources with pulled resources."""
    try:
        config = BuildConfig.from_yaml(config_file)
        comparator = ScenarioComparator(config)

        click.echo(f"Comparing built and pulled {resource}...")

        if not os.path.exists(config.output_dir):
            click.echo(
                f"Error: Built resources directory '{config.output_dir}' not found. Run 'build' first.",
                err=True,
            )
            raise click.Abort()

        if not os.path.exists(config.pulled_dir):
            click.echo(
                f"Error: Pulled resources directory '{config.pulled_dir}' not found. Run 'pull' first.",
                err=True,
            )
            raise click.Abort()

        if name:
            click.echo(f"Comparing {resource[:-1]}: {name}")
            comparison = comparator.compare_single(name)
            if comparison is None:
                click.echo(f"Error: {resource[:-1]} '{name}' not found in built or pulled resources.", err=True)
                raise click.Abort()
        else:
            click.echo(f"Comparing built and pulled {resource}...")
            comparison = comparator.compare_all()

        if format == "json":
            import json
            click.echo(json.dumps(comparison, indent=2))
        else:
            if name:
                comparator.print_single_comparison(comparison)
            else:
                comparator.print_comparison_table(comparison)

    except Exception as e:
        click.echo(f"Error comparing {resource}: {e}", err=True)
        raise click.Abort()


def main() -> None:
    """Main entry point for the CLI."""
    cli()


if __name__ == "__main__":
    main()