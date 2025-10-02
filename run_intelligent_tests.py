#!/usr/bin/env python3
"""Run intelligent AI-driven website tests"""

import asyncio
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.agent.agentic_core import AgenticWebsiteTestingAgent
from src.config.settings import Config


async def main():
    config = Config()

    print(f"Running INTELLIGENT tests for {config.target_url}")
    print("AI agent will decide what to test...\n")

    agent = AgenticWebsiteTestingAgent(
        url=config.target_url,
        headless=config.headless,
        openai_api_key=config.openai_api_key
    )

    results = await agent.run_intelligent()

    # Print AI analysis
    print("\n" + "=" * 60)
    print("INTELLIGENT TEST RESULTS")
    print("=" * 60)
    print(f"AI Goals: {', '.join(results['ai_analysis']['goals']['primary_goals'])}")
    print(f"Tests: {results['summary']['passed']}/{results['summary']['total_tests']}")
    print(f"Success Rate: {results['summary']['success_rate_percent']}%")
    print(f"\nRecommendations:")
    for rec in results['ai_analysis']['recommendations']:
        print(f"  - {rec}")
    print("=" * 60)

    sys.exit(0 if results['summary']['failed'] == 0 else 1)


if __name__ == "__main__":
    asyncio.run(main())