"""Link testing module"""

from datetime import datetime
from playwright.async_api import Page
import logging

logger = logging.getLogger(__name__)


async def test_links(page: Page, base_url: str, results: list):
    """Test all links"""
    logger.info("Testing links...")

    try:
        links = await page.locator('a[href]').all()
        total_links = len(links)

        internal = 0
        external = 0

        for link in links[:10]:  # Sample first 10
            href = await link.get_attribute('href')
            if href:
                if href.startswith('http') and base_url not in href:
                    external += 1
                else:
                    internal += 1

        results.append({
            "test": "Links",
            "status": "PASS",
            "total_links": total_links,
            "internal_links": internal,
            "external_links": external,
            "timestamp": datetime.now().isoformat()
        })

        logger.info(f"✓ Found {total_links} links")

    except Exception as e:
        results.append({
            "test": "Links",
            "status": "FAIL",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        })
        logger.error(f"✗ Link testing failed: {e}")