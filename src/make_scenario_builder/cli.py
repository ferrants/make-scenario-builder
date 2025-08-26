"""Command line interface for Make Scenario Builder."""

import click
import json
import os
from typing import Optional

from .models.config import BuildConfig
from .services.secrets import SecretsService
from .services.builder import ScenarioBuilder
from .services.make_client import MakeClient
from .services.comparator import ScenarioComparator


@click.group()
@click.version_option()
def cli() -> None:
    """Make Scenario Builder - Build, manage, and deploy Make.com scenarios."""
    pass


@cli.command()
@click.argument("config_file", type=click.Path(exists=True))
@click.option("--env-file", "-e", help="Path to .env file", default=".env")
@click.option(
    "--scenario",
    "-s",
    help="Build only a specific scenario by name",
)
def build(config_file: str, env_file: str, scenario: Optional[str]) -> None:
    """Build all scenarios defined in the config file."""
    try:
        config = BuildConfig.from_yaml(config_file)
        secrets = SecretsService(env_file)
        builder = ScenarioBuilder(config, secrets)

        if scenario:
            click.echo(f"Building scenario: {scenario}")
            result = builder.build_single(scenario)
            if result is None:
                click.echo(f"Error: Scenario '{scenario}' not found in configuration.", err=True)
                raise click.Abort()
            click.echo(f"  ✓ {result['name']} -> {result['output_path']}")
        else:
            click.echo(f"Building scenarios from {config_file}...")
            results = builder.build_all()
            click.echo(f"Successfully built {len(results)} scenarios:")
            for result in results:
                click.echo(f"  ✓ {result['name']} -> {result['output_path']}")

    except Exception as e:
        click.echo(f"Error building scenarios: {e}", err=True)
        raise click.Abort()


@cli.command()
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
def pull(config_file: str, env_file: str, scenario: Optional[str], team_id: Optional[int]) -> None:
    """Pull scenarios from the Make.com instance."""
    try:
        # Check if config file exists
        if not os.path.exists(config_file):
            click.echo(f"Error: Configuration file '{config_file}' not found.", err=True)
            click.echo("Please create a config.yaml file based on config.example.yaml", err=True)
            click.echo("Run: cp config.example.yaml config.yaml", err=True)
            raise click.Abort()

        # Check if .env file exists
        if not os.path.exists(env_file):
            click.echo(f"Error: Environment file '{env_file}' not found.", err=True)
            click.echo("Please create a .env file based on .env.example", err=True)
            click.echo("Run: cp .env.example .env", err=True)
            click.echo("Then edit .env to add your Make.com API key", err=True)
            raise click.Abort()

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

        # Test connection first
        click.echo("Testing connection to Make.com...")
        if not client.test_connection(team_id, config.make_instance.organization_id):
            click.echo("Error: Cannot connect to Make.com instance. Please check:", err=True)
            click.echo("  1. Your API key is correct in .env file", err=True)
            click.echo("  2. Your Make.com instance URL is correct in config.yaml", err=True)
            click.echo("  3. Your team_id or organization_id is correct in config.yaml", err=True)
            click.echo("  4. You have the necessary permissions", err=True)
            raise click.Abort()
        click.echo("✓ Connection successful")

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
            scenarios = client.get_all_scenarios(team_id)

            # Debug: Check what we got from the API
            if scenarios is None:
                click.echo("Error: API returned None instead of scenario list", err=True)
                raise click.Abort()

            click.echo(f"Found {len(scenarios)} scenarios")

            for scenario_data in scenarios:
                if scenario_data is None:
                    click.echo("Warning: Skipping None scenario data", err=True)
                    continue

                if 'name' not in scenario_data:
                    click.echo(f"Warning: Scenario missing 'name' field: {scenario_data}", err=True)
                    continue

                output_path = os.path.join(config.pulled_dir, f"{scenario_data['name']}.json")
                client.save_scenario(scenario_data, output_path)
                click.echo(f"  ✓ {scenario_data['name']} -> {output_path}")
            click.echo(f"Successfully pulled {len(scenarios)} scenarios")

    except ValueError as e:
        if "Required secret" in str(e):
            click.echo(f"Error: {e}", err=True)
            click.echo("Please check your .env file and ensure all required API keys are set.", err=True)
        else:
            click.echo(f"Configuration error: {e}", err=True)
        raise click.Abort()
    except Exception as e:
        click.echo(f"Error pulling scenarios: {e}", err=True)
        import traceback
        click.echo(f"Full traceback: {traceback.format_exc()}", err=True)
        raise click.Abort()


@cli.command()
@click.argument("config_file", type=click.Path(exists=True))
@click.option("--env-file", "-e", help="Path to .env file", default=".env")
@click.option(
    "--dry-run",
    is_flag=True,
    help="Show what would be uploaded without actually doing it",
)
@click.option(
    "--scenario",
    "-s",
    help="Push only a specific scenario by name",
)
@click.option(
    "--team-id",
    "-t",
    type=int,
    help="Team ID for the target team",
)
def push(config_file: str, env_file: str, dry_run: bool, scenario: Optional[str], team_id: Optional[int]) -> None:
    """Push built scenarios to the Make.com instance."""
    try:
        config = BuildConfig.from_yaml(config_file)
        secrets = SecretsService(env_file)

        api_key = secrets.get_required_secret(config.make_instance.api_key_env)
        client = MakeClient(config.make_instance.url, api_key)

        if dry_run:
            click.echo("DRY RUN - No scenarios will be uploaded")

        click.echo(f"Pushing scenarios to {config.make_instance.url}...")

        if not os.path.exists(config.output_dir):
            click.echo(
                f"Error: Built scenarios directory '{config.output_dir}' not found. Run 'build' first.",
                err=True,
            )
            raise click.Abort()

        if scenario:
            scenario_file = f"{scenario}.json"
            scenario_path = os.path.join(config.output_dir, scenario_file)

            if not os.path.exists(scenario_path):
                click.echo(f"Error: Built scenario '{scenario}' not found at {scenario_path}. Run 'build' first.", err=True)
                raise click.Abort()

            if dry_run:
                click.echo(f"  Would upload: {scenario} from {scenario_path}")
            else:
                click.echo(f"Pushing scenario: {scenario}")
                with open(scenario_path, "r") as f:
                    scenario_data = json.load(f)
                result = client.create_scenario(scenario_data)
                click.echo(f"  ✓ {scenario} -> {result['id']}")
        else:
            scenario_files = [
                f for f in os.listdir(config.output_dir) if f.endswith(".json")
            ]

            for scenario_file in scenario_files:
                scenario_path = os.path.join(config.output_dir, scenario_file)
                scenario_name = os.path.splitext(scenario_file)[0]

                if dry_run:
                    click.echo(f"  Would upload: {scenario_name} from {scenario_path}")
                else:
                    with open(scenario_path, "r") as f:
                        scenario_data = json.load(f)
                    result = client.create_scenario(scenario_data)
                    click.echo(f"  ✓ {scenario_name} -> {result['id']}")

            if not dry_run:
                click.echo(f"Successfully pushed {len(scenario_files)} scenarios")

    except Exception as e:
        click.echo(f"Error pushing scenarios: {e}", err=True)
        raise click.Abort()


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
    "--scenario",
    "-s",
    help="Compare only a specific scenario by name",
)
def compare(config_file: str, format: str, scenario: Optional[str]) -> None:
    """Compare built scenarios with pulled scenarios."""
    try:
        config = BuildConfig.from_yaml(config_file)
        comparator = ScenarioComparator(config)

        click.echo("Comparing built and pulled scenarios...")

        if not os.path.exists(config.output_dir):
            click.echo(
                f"Error: Built scenarios directory '{config.output_dir}' not found. Run 'build' first.",
                err=True,
            )
            raise click.Abort()

        if not os.path.exists(config.pulled_dir):
            click.echo(
                f"Error: Pulled scenarios directory '{config.pulled_dir}' not found. Run 'pull' first.",
                err=True,
            )
            raise click.Abort()

        if scenario:
            click.echo(f"Comparing scenario: {scenario}")
            comparison = comparator.compare_single(scenario)
            if comparison is None:
                click.echo(f"Error: Scenario '{scenario}' not found in built or pulled scenarios.", err=True)
                raise click.Abort()
        else:
            click.echo("Comparing built and pulled scenarios...")
            comparison = comparator.compare_all()

        if format == "json":
            import json

            click.echo(json.dumps(comparison, indent=2))
        else:
            if scenario:
                comparator.print_single_comparison(comparison)
            else:
                comparator.print_comparison_table(comparison)

    except Exception as e:
        click.echo(f"Error comparing scenarios: {e}", err=True)
        raise click.Abort()


def main() -> None:
    """Main entry point for the CLI."""
    cli()
