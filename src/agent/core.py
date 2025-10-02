"""Main website testing agent"""

import asyncio
from datetime import datetime
from pathlib import Path
from typing import Dict, List
from playwright.async_api import async_playwright, Page
import logging

from .tests.test_forms import test_forms
from .tests.test_images import test_images
from .tests.test_page_load import test_page_load
from .tests.test_links import test_links
from .tests.test_responsive import test_responsive

logger = logging.getLogger(__name__)


class WebsiteTestingAgent:
    """Orchestrates website testing"""

    def __init__(self, url: str, headless: bool = True):
        self.url = url
        self.headless = headless
        self.screenshot_dir = Path("screenshots")
        self.screenshot_dir.mkdir(exist_ok=True)
        self.test_results: List[Dict] = []

    async def run(self) -> Dict:
        """Run all tests"""
        logger.info(f"Starting tests for {self.url}")

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            page = await browser.new_page()

            try:
                # Run all test modules
                await test_page_load(page, self.url, self.test_results, self.screenshot_dir)
                await test_links(page, self.url, self.test_results)
                await test_images(page, self.test_results)
                await test_forms(page, self.url, self.test_results)
                await test_responsive(page, self.test_results, self.screenshot_dir)

                return self._generate_report()

            finally:
                await browser.close()

    def _generate_report(self) -> Dict:
        """Generate test report"""
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r['status'] == 'PASS')
        failed = sum(1 for r in self.test_results if r['status'] == 'FAIL')

        report = {
            "website": self.url,
            "test_timestamp": datetime.now().isoformat(),
            "summary": {
                "total_tests": total,
                "passed": passed,
                "failed": failed,
                "success_rate_percent": round((passed / total * 100), 1) if total > 0 else 0
            },
            "results": self.test_results
        }

        # Save report
        import json
        with open("test_report.json", "w") as f:
            json.dump(report, f, indent=2)

        return report