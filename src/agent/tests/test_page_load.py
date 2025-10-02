"""Page load testing module"""

from datetime import datetime
from pathlib import Path
from playwright.async_api import Page
import logging

logger = logging.getLogger(__name__)


async def test_page_load(page: Page, url: str, results: list, screenshot_dir: Path):
    """Test page loading"""
    logger.info("Testing page load...")

    start_time = datetime.now()

    try:
        response = await page.goto(url, wait_until="networkidle")
        load_time = (datetime.now() - start_time).total_seconds()

        await page.screenshot(path=screenshot_dir / "homepage.png")

        results.append({
            "test": "Page Load",
            "status": "PASS" if response.status == 200 else "FAIL",
            "load_time_seconds": round(load_time, 2),
            "status_code": response.status,
            "timestamp": datetime.now().isoformat()
        })

        logger.info(f"✓ Page loaded in {load_time:.2f}s")

    except Exception as e:
        results.append({
            "test": "Page Load",
            "status": "FAIL",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        })
        logger.error(f"✗ Page load failed: {e}")