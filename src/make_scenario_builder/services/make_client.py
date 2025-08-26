"""Make.com API client for interacting with Make.com instances."""

import json
import requests
import uuid
from typing import Dict, List, Any, Optional
from urllib.parse import urljoin


class MakeClient:
    """Client for interacting with Make.com REST API."""

    def __init__(self, base_url: str, api_key: str) -> None:
        """Initialize the Make.com client.

        Args:
            base_url: Base URL of the Make.com instance
            api_key: API key for authentication
        """
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update(
            {"Authorization": f"Token {api_key}", "Content-Type": "application/json"}
        )

    def get_all_scenarios(self, team_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get all scenarios from the Make.com instance.

        Args:
            team_id: Optional team ID to filter scenarios

        Returns:
            List of scenario dictionaries
        """
        url = urljoin(self.base_url, "/api/v2/scenarios")
        params = {}
        if team_id:
            params["teamId"] = team_id

        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()

            scenarios_data = response.json()

            # Debug: Check the response structure
            if scenarios_data is None:
                print(f"Warning: API returned None for {url}")
                return []

            # Handle different response formats
            if isinstance(scenarios_data, list):
                # Some APIs return the list directly
                return scenarios_data
            elif isinstance(scenarios_data, dict):
                # Most APIs return a dict with a 'scenarios' key
                scenarios = scenarios_data.get("scenarios")
                if scenarios is None:
                    print(f"Warning: API response missing 'scenarios' key: {list(scenarios_data.keys())}")
                    return []
                elif not isinstance(scenarios, list):
                    print(f"Warning: 'scenarios' is not a list: {type(scenarios)}")
                    return []
                return scenarios
            else:
                print(f"Warning: Unexpected API response type: {type(scenarios_data)}")
                return []

        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            raise
        except ValueError as e:
            print(f"Failed to parse JSON response: {e}")
            raise

    def get_scenario(self, scenario_id: int) -> Dict[str, Any]:
        """Get a specific scenario by ID.

        Args:
            scenario_id: The scenario ID

        Returns:
            Scenario dictionary
        """
        url = urljoin(self.base_url, f"/api/v2/scenarios/{scenario_id}")
        response = self.session.get(url)
        response.raise_for_status()

        return response.json()

    def get_scenario_by_name(self, scenario_name: str, team_id: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """Get a specific scenario by name.

        Args:
            scenario_name: The scenario name
            team_id: Optional team ID to filter scenarios

        Returns:
            Scenario dictionary, or None if not found
        """
        scenarios = self.get_all_scenarios(team_id)
        for scenario in scenarios:
            if scenario.get("name") == scenario_name:
                return scenario
        return None

    def create_scenario(self, scenario_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new scenario.

        Args:
            scenario_data: Scenario data dictionary

        Returns:
            Response from the Make.com API
        """
        url = urljoin(self.base_url, "/api/v2/scenarios")
        response = self.session.post(url, json=scenario_data)
        response.raise_for_status()

        return response.json()

    def update_scenario(self, scenario_id: int, scenario_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing scenario.

        Args:
            scenario_id: ID of the scenario to update
            scenario_data: Updated scenario data

        Returns:
            Response from the Make.com API
        """
        url = urljoin(self.base_url, f"/api/v2/scenarios/{scenario_id}")
        response = self.session.patch(url, json=scenario_data)
        response.raise_for_status()

        return response.json()

    def delete_scenario(self, scenario_id: int) -> Dict[str, Any]:
        """Delete a scenario.

        Args:
            scenario_id: ID of the scenario to delete

        Returns:
            Response from the Make.com API
        """
        url = urljoin(self.base_url, f"/api/v2/scenarios/{scenario_id}")
        response = self.session.delete(url)
        response.raise_for_status()

        return response.json()

    def clone_scenario(self, scenario_id: int, **kwargs) -> Dict[str, Any]:
        """Clone a scenario.

        Args:
            scenario_id: ID of the scenario to clone
            **kwargs: Additional parameters for cloning

        Returns:
            Response from the Make.com API
        """
        url = urljoin(self.base_url, f"/api/v2/scenarios/{scenario_id}/clone")
        response = self.session.post(url, json=kwargs)
        response.raise_for_status()

        return response.json()

    def activate_scenario(self, scenario_id: int) -> Dict[str, Any]:
        """Activate a scenario.

        Args:
            scenario_id: ID of the scenario to activate

        Returns:
            Response from the Make.com API
        """
        url = urljoin(self.base_url, f"/api/v2/scenarios/{scenario_id}/start")
        response = self.session.post(url)
        response.raise_for_status()

        return response.json()

    def deactivate_scenario(self, scenario_id: int) -> Dict[str, Any]:
        """Deactivate a scenario.

        Args:
            scenario_id: ID of the scenario to deactivate

        Returns:
            Response from the Make.com API
        """
        url = urljoin(self.base_url, f"/api/v2/scenarios/{scenario_id}/stop")
        response = self.session.post(url)
        response.raise_for_status()

        return response.json()

    def run_scenario(self, scenario_id: int, inputs: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Run a scenario.

        Args:
            scenario_id: ID of the scenario to run
            inputs: Optional scenario inputs

        Returns:
            Response from the Make.com API
        """
        url = urljoin(self.base_url, f"/api/v2/scenarios/{scenario_id}/run")
        data = inputs or {}
        response = self.session.post(url, json=data)
        response.raise_for_status()

        return response.json()

    def get_scenario_blueprint(self, scenario_id: int) -> Dict[str, Any]:
        """Get a scenario's blueprint.

        Args:
            scenario_id: The scenario ID

        Returns:
            Scenario blueprint dictionary
        """
        url = urljoin(self.base_url, f"/api/v2/scenarios/{scenario_id}/blueprint")
        response = self.session.get(url)
        response.raise_for_status()

        return response.json()

    def save_scenario(self, scenario: Dict[str, Any], output_path: str) -> None:
        """Save a scenario to a JSON file.

        Args:
            scenario: Scenario dictionary
            output_path: Path to save the scenario file
        """
        with open(output_path, "w") as f:
            json.dump(scenario, f, indent=2)

    def test_connection(self, team_id: Optional[int] = None, organization_id: Optional[int] = None) -> bool:
        """Test the connection to the Make.com instance.

        Args:
            team_id: Optional team ID for API authentication
            organization_id: Optional organization ID for API authentication

        Returns:
            True if connection is successful, False otherwise
        """
        try:
            url = urljoin(self.base_url, "/api/v2/scenarios")
            params = {}
            if team_id is not None:
                params["teamId"] = team_id
            elif organization_id is not None:
                params["organizationId"] = organization_id
            # print(f"url {url} params {params}")

            response = self.session.get(url, params=params)
            # print(f"response_code {response.status_code}")
            # print body
            # print(f"response_body {response.text}")
            return response.status_code == 200
        except Exception:
            return False
