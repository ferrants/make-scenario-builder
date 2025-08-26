"""Make.com AI Agent API client for managing AI agents (beta feature)."""

import json
from typing import Dict, List, Any, Optional
from urllib.parse import urljoin

from .make_client import MakeClient


class AIAgentClient:
    """Client for interacting with Make.com AI Agent API (beta)."""

    def __init__(self, base_url: str, api_key: str) -> None:
        """Initialize the AI agent client.

        Args:
            base_url: Base URL of the Make.com instance
            api_key: API key for authentication
        """
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.session = MakeClient(base_url, api_key).session

    def get_agents(self, team_id: int) -> List[Dict[str, Any]]:
        """Get all AI agents for a team.

        Args:
            team_id: The team ID

        Returns:
            List of AI agent dictionaries
        """
        url = urljoin(self.base_url, "/api/v2/ai-agents/v1/agents")
        params = {"teamId": team_id}
        response = self.session.get(url, params=params)
        response.raise_for_status()

        return response.json()

    def get_agent(self, agent_id: str, team_id: int) -> Dict[str, Any]:
        """Get a specific AI agent by ID.

        Args:
            agent_id: The agent ID
            team_id: The team ID

        Returns:
            AI agent dictionary
        """
        url = urljoin(self.base_url, f"/api/v2/ai-agents/v1/agents/{agent_id}")
        params = {"teamId": team_id}
        response = self.session.get(url, params=params)
        response.raise_for_status()

        return response.json()

    def create_agent(self, agent_data: Dict[str, Any], team_id: int) -> Dict[str, Any]:
        """Create a new AI agent.

        Args:
            agent_data: Agent data dictionary
            team_id: The team ID

        Returns:
            Response from the Make.com API
        """
        url = urljoin(self.base_url, "/api/v2/ai-agents/v1/agents")
        params = {"teamId": team_id}
        response = self.session.post(url, params=params, json=agent_data)
        response.raise_for_status()

        return response.json()

    def update_agent(self, agent_id: str, agent_data: Dict[str, Any], team_id: int) -> Dict[str, Any]:
        """Update an existing AI agent.

        Args:
            agent_id: The agent ID
            agent_data: Updated agent data
            team_id: The team ID

        Returns:
            Response from the Make.com API
        """
        url = urljoin(self.base_url, f"/api/v2/ai-agents/v1/agents/{agent_id}")
        params = {"teamId": team_id}
        response = self.session.patch(url, params=params, json=agent_data)
        response.raise_for_status()

        return response.json()

    def delete_agent(self, agent_id: str, team_id: int) -> Dict[str, Any]:
        """Delete an AI agent.

        Args:
            agent_id: The agent ID
            team_id: The team ID

        Returns:
            Response from the Make.com API
        """
        url = urljoin(self.base_url, f"/api/v2/ai-agents/v1/agents/{agent_id}")
        params = {"teamId": team_id}
        response = self.session.delete(url, params=params)
        response.raise_for_status()

        return response.json()

    def run_agent(self, agent_id: str, messages: List[Dict[str, Any]], team_id: int, **kwargs) -> Dict[str, Any]:
        """Run an AI agent.

        Args:
            agent_id: The agent ID
            messages: List of message dictionaries
            team_id: The team ID
            **kwargs: Additional parameters

        Returns:
            Response from the Make.com API
        """
        url = urljoin(self.base_url, f"/api/v2/ai-agents/v1/agents/{agent_id}/run")
        params = {"teamId": team_id}
        data = {"messages": messages, **kwargs}
        response = self.session.post(url, params=params, json=data)
        response.raise_for_status()

        return response.json()

    def run_agent_stream(self, agent_id: str, messages: List[Dict[str, Any]], team_id: int, **kwargs) -> Any:
        """Run an AI agent with streaming response.

        Args:
            agent_id: The agent ID
            messages: List of message dictionaries
            team_id: The team ID
            **kwargs: Additional parameters

        Returns:
            Streaming response from the Make.com API
        """
        url = urljoin(self.base_url, f"/api/v2/ai-agents/v1/agents/{agent_id}/run/stream")
        params = {"teamId": team_id}
        data = {"messages": messages, **kwargs}
        response = self.session.post(url, params=params, json=data, stream=True)
        response.raise_for_status()

        return response

    def save_agent(self, agent: Dict[str, Any], output_path: str) -> None:
        """Save an AI agent to a JSON file.

        Args:
            agent: AI agent dictionary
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