# tests/test_agent.py
import pytest
from src.agent.core import WebsiteTestingAgent


def test_agent_creation():
    """Test that agent can be created"""
    agent = WebsiteTestingAgent(url="https://example.com")
    assert agent.url == "https://example.com"


@pytest.mark.asyncio
async def test_agent_runs():
    """Test that agent can run"""
    agent = WebsiteTestingAgent(url="https://example.com", headless=True)
    # Add actual test logic
    assert True  # Placeholder

# Run with: pytest tests/