"""Validation utilities for Make.com scenarios and configurations."""

import json
from typing import Dict, Any, List
from jsonschema import validate, ValidationError


def validate_scenario(scenario_data: Dict[str, Any]) -> List[str]:
    """Validate a Make.com scenario structure.

    Args:
        scenario_data: Scenario data dictionary

    Returns:
        List of validation errors (empty if valid)
    """
    errors = []

    # Check required fields
    required_fields = ["name"]
    for field in required_fields:
        if field not in scenario_data:
            errors.append(f"Missing required field: {field}")

    # Validate scenario structure if blueprint exists
    if "blueprint" in scenario_data:
        blueprint_errors = validate_blueprint(scenario_data["blueprint"])
        errors.extend(blueprint_errors)

    return errors


def validate_blueprint(blueprint: Dict[str, Any]) -> List[str]:
    """Validate a scenario blueprint.

    Args:
        blueprint: Blueprint data dictionary

    Returns:
        List of validation errors
    """
    errors = []

    # Check for required blueprint fields
    if "nodes" in blueprint:
        if not isinstance(blueprint["nodes"], list):
            errors.append("'nodes' must be a list")
        else:
            for i, node in enumerate(blueprint["nodes"]):
                node_errors = validate_node(node, i)
                errors.extend(node_errors)

    if "connections" in blueprint:
        if not isinstance(blueprint["connections"], list):
            errors.append("'connections' must be a list")

    return errors


def validate_node(node: Dict[str, Any], index: int) -> List[str]:
    """Validate a single scenario node.

    Args:
        node: Node data dictionary
        index: Node index for error reporting

    Returns:
        List of validation errors
    """
    errors = []

    required_fields = ["name", "type"]
    for field in required_fields:
        if field not in node:
            errors.append(f"Node {index}: Missing required field '{field}'")

    return errors


def validate_config_file(config_path: str) -> List[str]:
    """Validate a configuration file.

    Args:
        config_path: Path to the configuration file

    Returns:
        List of validation errors
    """
    errors = []

    try:
        from ..models.config import BuildConfig

        BuildConfig.from_yaml(config_path)
    except FileNotFoundError:
        errors.append(f"Configuration file not found: {config_path}")
    except Exception as e:
        errors.append(f"Invalid configuration: {str(e)}")

    return errors