"""Make.com Tool API client for managing scenario tools."""

import json
from typing import Dict, List, Any, Optional
from urllib.parse import urljoin

from .make_client import MakeClient


class ToolClient:
    """Client for interacting with Make.com Tool API."""

    def __init__(self, base_url: str, api_key: str) -> None:
        """Initialize the tool client.

        Args:
            base_url: Base URL of the Make.com instance
            api_key: API key for authentication
        """
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.session = MakeClient(base_url, api_key).session

    def update_tool_config(self, scenario_id: int, config_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update tool configuration for a scenario.

        Args:
            scenario_id: The scenario ID
            config_data: Tool configuration data

        Returns:
            Response from the Make.com API
        """
        url = urljoin(self.base_url, f"/api/v2/scenarios/tools/{scenario_id}")
        response = self.session.patch(url, json=config_data)
        response.raise_for_status()

        return response.json()

    def save_tool_config(self, config: Dict[str, Any], output_path: str) -> None:
        """Save a tool configuration to a JSON file.

        Args:
            config: Tool configuration dictionary
            output_path: Path to save the configuration file
        """
        with open(output_path, "w") as f:
            json.dump(config, f, indent=2)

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