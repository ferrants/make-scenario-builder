"""Scenario comparison service for comparing built and pulled scenarios."""

import json
import os
from typing import Dict, List, Any, Optional, Set
from difflib import unified_diff

from ..models.config import BuildConfig


class ScenarioComparator:
    """Service for comparing built and pulled scenarios."""

    def __init__(self, config: BuildConfig) -> None:
        """Initialize the scenario comparator.

        Args:
            config: Build configuration
        """
        self.config = config

    def compare_all(self) -> Dict[str, Any]:
        """Compare all built scenarios with pulled scenarios.

        Returns:
            Comparison results dictionary
        """
        built_scenarios = self._load_scenarios(self.config.output_dir)
        pulled_scenarios = self._load_scenarios(self.config.pulled_dir)

        built_names = set(built_scenarios.keys())
        pulled_names = set(pulled_scenarios.keys())

        comparison = {
            "summary": {
                "built_count": len(built_names),
                "pulled_count": len(pulled_names),
                "common_count": len(built_names & pulled_names),
                "only_built": list(built_names - pulled_names),
                "only_pulled": list(pulled_names - built_names),
            },
            "scenarios": {},
        }

        # Compare common scenarios
        for name in built_names & pulled_names:
            comparison["scenarios"][name] = self._compare_scenarios(
                built_scenarios[name], pulled_scenarios[name], name
            )

        # Mark scenarios that exist only in one set
        for name in built_names - pulled_names:
            comparison["scenarios"][name] = {
                "status": "only_built",
                "differences": [],
                "identical": False,
            }

        for name in pulled_names - built_names:
            comparison["scenarios"][name] = {
                "status": "only_pulled",
                "differences": [],
                "identical": False,
            }

        return comparison

    def compare_single(self, scenario_name: str) -> Optional[Dict[str, Any]]:
        """Compare a single scenario by name.

        Args:
            scenario_name: Name of the scenario to compare

        Returns:
            Comparison result dictionary, or None if scenario not found
        """
        built_scenarios = self._load_scenarios(self.config.output_dir)
        pulled_scenarios = self._load_scenarios(self.config.pulled_dir)

        # Check if scenario exists in either built or pulled
        if scenario_name not in built_scenarios and scenario_name not in pulled_scenarios:
            return None

        if scenario_name in built_scenarios and scenario_name in pulled_scenarios:
            # Both exist - compare them
            result = self._compare_scenarios(
                built_scenarios[scenario_name],
                pulled_scenarios[scenario_name],
                scenario_name
            )
        elif scenario_name in built_scenarios:
            # Only in built
            result = {
                "status": "only_built",
                "differences": [],
                "identical": False,
            }
        else:
            # Only in pulled
            result = {
                "status": "only_pulled",
                "differences": [],
                "identical": False,
            }

        return {
            "scenario_name": scenario_name,
            "result": result
        }

    def _load_scenarios(self, directory: str) -> Dict[str, Dict[str, Any]]:
        """Load all scenario files from a directory.

        Args:
            directory: Directory containing scenario JSON files

        Returns:
            Dictionary mapping scenario names to scenario data
        """
        scenarios = {}

        if not os.path.exists(directory):
            return scenarios

        for filename in os.listdir(directory):
            if filename.endswith(".json"):
                scenario_name = os.path.splitext(filename)[0]
                filepath = os.path.join(directory, filename)

                try:
                    with open(filepath, "r") as f:
                        scenarios[scenario_name] = json.load(f)
                except (json.JSONDecodeError, IOError) as e:
                    print(f"Warning: Could not load scenario {filepath}: {e}")

        return scenarios

    def _compare_scenarios(
        self, built: Dict[str, Any], pulled: Dict[str, Any], name: str
    ) -> Dict[str, Any]:
        """Compare two scenario dictionaries.

        Args:
            built: Built scenario data
            pulled: Pulled scenario data
            name: Scenario name

        Returns:
            Comparison result dictionary
        """
        # Normalize scenarios for comparison (remove timestamps, IDs, etc.)
        built_normalized = self._normalize_scenario(built)
        pulled_normalized = self._normalize_scenario(pulled)

        differences = []
        identical = built_normalized == pulled_normalized

        if not identical:
            differences = self._find_differences(built_normalized, pulled_normalized)

        return {
            "status": "identical" if identical else "different",
            "differences": differences,
            "identical": identical,
        }

    def _normalize_scenario(self, scenario: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize a scenario for comparison by removing volatile fields.

        Args:
            scenario: Original scenario data

        Returns:
            Normalized scenario data
        """
        normalized = scenario.copy()

        # Remove fields that change between builds/pulls
        fields_to_remove = ["id", "createdAt", "updatedAt", "versionId"]

        for field in fields_to_remove:
            normalized.pop(field, None)

        return normalized

    def _find_differences(
        self, built: Dict[str, Any], pulled: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Find specific differences between two scenarios.

        Args:
            built: Built scenario data
            pulled: Pulled scenario data

        Returns:
            List of difference descriptions
        """
        differences = []

        # Convert to JSON strings for diff comparison
        built_json = json.dumps(built, indent=2, sort_keys=True)
        pulled_json = json.dumps(pulled, indent=2, sort_keys=True)

        # Generate unified diff
        diff_lines = list(
            unified_diff(
                built_json.splitlines(keepends=True),
                pulled_json.splitlines(keepends=True),
                fromfile="built",
                tofile="pulled",
                lineterm="",
            )
        )

        if diff_lines:
            differences.append(
                {
                    "type": "content_diff",
                    "description": "Scenario content differs",
                    "diff": "".join(diff_lines),
                }
            )

        return differences

    def print_comparison_table(self, comparison: Dict[str, Any]) -> None:
        """Print a formatted comparison table.

        Args:
            comparison: Comparison results from compare_all()
        """
        summary = comparison["summary"]

        print("\n=== Scenario Comparison Summary ===")
        print(f"Built scenarios: {summary['built_count']}")
        print(f"Pulled scenarios: {summary['pulled_count']}")
        print(f"Common scenarios: {summary['common_count']}")

        if summary["only_built"]:
            print(f"Only in built: {', '.join(summary['only_built'])}")

        if summary["only_pulled"]:
            print(f"Only in pulled: {', '.join(summary['only_pulled'])}")

        print("\n=== Individual Scenario Status ===")
        print(f"{'Scenario Name':<30} {'Status':<15} {'Differences'}")
        print("-" * 60)

        for name, result in comparison["scenarios"].items():
            status = result["status"]
            diff_count = len(result["differences"])
            diff_text = f"{diff_count} differences" if diff_count > 0 else "None"

            status_symbol = {
                "identical": "✓",
                "different": "✗",
                "only_built": "→",
                "only_pulled": "←",
            }.get(status, "?")

            print(f"{name:<30} {status_symbol} {status:<14} {diff_text}")

        # Show detailed differences for non-identical scenarios
        for name, result in comparison["scenarios"].items():
            if result["status"] == "different" and result["differences"]:
                print(f"\n--- Differences in {name} ---")
                for diff in result["differences"]:
                    if diff["type"] == "content_diff":
                        print(diff["diff"])

    def print_single_comparison(self, comparison: Dict[str, Any]) -> None:
        """Print a formatted comparison for a single scenario.

        Args:
            comparison: Comparison result from compare_single()
        """
        scenario_name = comparison["scenario_name"]
        result = comparison["result"]
        status = result["status"]

        print(f"\n=== Scenario Comparison: {scenario_name} ===")

        status_messages = {
            "identical": "✓ Scenarios are identical",
            "different": "✗ Scenarios differ",
            "only_built": "→ Scenario exists only in built directory",
            "only_pulled": "← Scenario exists only in pulled directory",
        }

        print(status_messages.get(status, f"? Unknown status: {status}"))

        if result["differences"]:
            print(f"\nFound {len(result['differences'])} differences:")
            for diff in result["differences"]:
                if diff["type"] == "content_diff":
                    print("\n--- Content Differences ---")
                    print(diff["diff"])
        elif status == "different":
            print("\nScenarios differ but no detailed differences available.")
        elif status == "identical":
            print("\nNo differences found.")