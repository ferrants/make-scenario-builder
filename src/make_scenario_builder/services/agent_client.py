"""Make.com Agent API client for managing regular agents."""

import json
from typing import Dict, List, Any, Optional
from urllib.parse import urljoin

from .make_client import MakeClient


class AgentClient:
    """Client for interacting with Make.com Agent API."""

    def __init__(self, base_url: str, api_key: str) -> None:
        """Initialize the agent client.

        Args:
            base_url: Base URL of the Make.com instance
            api_key: API key for authentication
        """
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.session = MakeClient(base_url, api_key).session

    def get_agents(self, organization_id: int) -> List[Dict[str, Any]]:
        """Get all agents for an organization.

        Args:
            organization_id: The organization ID

        Returns:
            List of agent dictionaries
        """
        url = urljoin(self.base_url, "/api/v2/agents")
        params = {"organizationId": organization_id}
        response = self.session.get(url, params=params)
        response.raise_for_status()

        data = response.json()
        return data.get("agents", [])

    def get_agent(self, agent_id: str, organization_id: int) -> Dict[str, Any]:
        """Get a specific agent by ID.

        Args:
            agent_id: The agent ID
            organization_id: The organization ID

        Returns:
            Agent dictionary
        """
        url = urljoin(self.base_url, f"/api/v2/agents/{agent_id}")
        params = {"organizationId": organization_id}
        response = self.session.get(url, params=params)
        response.raise_for_status()

        data = response.json()
        return data.get("agent", {})

    def create_agent(self, agent_data: Dict[str, Any], organization_id: int) -> Dict[str, Any]:
        """Create a new agent.

        Args:
            agent_data: Agent data dictionary
            organization_id: The organization ID

        Returns:
            Response from the Make.com API
        """
        url = urljoin(self.base_url, f"/api/v2/agents/{agent_data['id']}")
        params = {"organizationId": organization_id}
        response = self.session.post(url, params=params, json=agent_data)
        response.raise_for_status()

        return response.json()

    def update_agent(self, agent_id: str, agent_data: Dict[str, Any], organization_id: int) -> Dict[str, Any]:
        """Update an existing agent.

        Args:
            agent_id: The agent ID
            agent_data: Updated agent data
            organization_id: The organization ID

        Returns:
            Response from the Make.com API
        """
        url = urljoin(self.base_url, f"/api/v2/agents/{agent_id}")
        params = {"organizationId": organization_id}
        response = self.session.patch(url, params=params, json=agent_data)
        response.raise_for_status()

        return response.json()

    def delete_agent(self, agent_id: str, organization_id: int) -> Dict[str, Any]:
        """Delete an agent.

        Args:
            agent_id: The agent ID
            organization_id: The organization ID

        Returns:
            Response from the Make.com API
        """
        url = urljoin(self.base_url, f"/api/v2/agents/{agent_id}")
        params = {"organizationId": organization_id}
        response = self.session.delete(url, params=params)
        response.raise_for_status()

        return response.json()

    def save_agent(self, agent: Dict[str, Any], output_path: str) -> None:
        """Save an agent to a JSON file.

        Args:
            agent: Agent dictionary
            output_path: Path to save the agent file
        """
        with open(output_path, "w") as f:
            json.dump(agent, f, indent=2)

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