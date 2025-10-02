"""Responsive design testing module"""

from datetime import datetime
from pathlib import Path
from playwright.async_api import Page
import logging

logger = logging.getLogger(__name__)


async def test_responsive(page: Page, results: list, screenshot_dir: Path):
    """Test responsive design across viewports"""
    logger.info("Testing responsive design...")

    viewports = [
        {"name": "mobile", "width": 375, "height": 667},
        {"name": "tablet", "width": 768, "height": 1024},
        {"name": "desktop", "width": 1920, "height": 1080}
    ]

    try:
        responsive_results = []

        for viewport in viewports:
            # Set viewport size (only pass width and height)
            await page.set_viewport_size({
                "width": viewport["width"],
                "height": viewport["height"]
            })
            await page.wait_for_timeout(1000)

            # Screenshot with device name
            await page.screenshot(
                path=screenshot_dir / f"responsive_{viewport['name']}.png"
            )

            # Check if content fits
            body_width = await page.evaluate('document.body.scrollWidth')
            is_responsive = body_width <= viewport["width"] * 1.1

            responsive_results.append({
                "viewport": viewport["name"],
                "width": viewport["width"],
                "responsive": is_responsive
            })

            logger.info(f"  {viewport['name']}: {'✓' if is_responsive else '✗'}")

        all_responsive = all(r["responsive"] for r in responsive_results)
        status = "PASS" if all_responsive else "WARNING"

        results.append({
            "test": "Responsive Design",
            "status": status,
            "viewports_tested": responsive_results,
            "timestamp": datetime.now().isoformat()
        })

        logger.info(f"✓ Responsive test: {status}")

    except Exception as e:
        results.append({
            "test": "Responsive Design",
            "status": "FAIL",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        })
        logger.error(f"✗ Responsive testing failed: {e}")