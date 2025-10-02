#!/usr/bin/env python3
"""Run comprehensive website tests"""

import asyncio
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.agent.core import WebsiteTestingAgent
from src.config.settings import Config


async def main():
    config = Config()

    print(f"Running COMPREHENSIVE tests for {config.target_url}")

    agent = WebsiteTestingAgent(
        url=config.target_url,
        headless=config.headless
    )

    results = await agent.run()

    # Print summary
    print("\n" + "=" * 60)
    print("COMPREHENSIVE TEST RESULTS")
    print("=" * 60)
    print(f"Tests: {results['summary']['passed']}/{results['summary']['total_tests']}")
    print(f"Success Rate: {results['summary']['success_rate_percent']}%")
    print("=" * 60)

    sys.exit(0 if results['summary']['failed'] == 0 else 1)


if __name__ == "__main__":
    asyncio.run(main())