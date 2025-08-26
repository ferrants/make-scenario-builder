"""Make.com Blueprint API client for managing scenario blueprints."""

import json
from typing import Dict, List, Any, Optional
from urllib.parse import urljoin

from .make_client import MakeClient


class BlueprintClient:
    """Client for interacting with Make.com Blueprint API."""

    def __init__(self, base_url: str, api_key: str) -> None:
        """Initialize the blueprint client.

        Args:
            base_url: Base URL of the Make.com instance
            api_key: API key for authentication
        """
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.session = MakeClient(base_url, api_key).session

    def get_blueprint(self, scenario_id: int, blueprint_id: Optional[int] = None, draft: bool = False) -> Dict[str, Any]:
        """Get a blueprint for a scenario.

        Args:
            scenario_id: The scenario ID
            blueprint_id: Optional specific blueprint version ID
            draft: Whether to get the draft version

        Returns:
            Blueprint dictionary
        """
        url = urljoin(self.base_url, f"/api/v2/scenarios/{scenario_id}/blueprint")
        params = {}
        if blueprint_id:
            params["blueprintId"] = blueprint_id
        if draft:
            params["draft"] = "true"

        response = self.session.get(url, params=params)
        response.raise_for_status()

        return response.json()

    def get_blueprint_versions(self, scenario_id: int) -> List[Dict[str, Any]]:
        """Get all blueprint versions for a scenario.

        Args:
            scenario_id: The scenario ID

        Returns:
            List of blueprint version dictionaries
        """
        url = urljoin(self.base_url, f"/api/v2/scenarios/{scenario_id}/blueprints")
        response = self.session.get(url)
        response.raise_for_status()

        return response.json()

    def save_blueprint(self, blueprint: Dict[str, Any], output_path: str) -> None:
        """Save a blueprint to a JSON file.

        Args:
            blueprint: Blueprint dictionary
            output_path: Path to save the blueprint file
        """
        with open(output_path, "w") as f:
            json.dump(blueprint, f, indent=2)

    def test_connection(self) -> bool:
        """Test the connection to the Make.com instance.

        Returns:
            True if connection is successful, False otherwise
        """
        try:
            url = urljoin(self.base_url, "/api/v2/scenarios")
            response = self.session.get(url)
            return response.status_code == 200
        except Exception:
            return False