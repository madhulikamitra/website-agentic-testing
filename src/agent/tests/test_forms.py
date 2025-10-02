"""Form testing module"""

from datetime import datetime
from playwright.async_api import Page
import logging

logger = logging.getLogger(__name__)


async def test_forms(page: Page, base_url: str, results: list):
    """Test forms across multiple pages"""
    logger.info("Testing forms...")

    try:
        # Pages to check for forms
        pages_to_check = [
            base_url,
            f"{base_url.rstrip('/')}/contact",
            f"{base_url.rstrip('/')}/sponsorship",
            f"{base_url.rstrip('/')}/membership"
        ]

        total_forms = 0
        pages_with_forms = []

        for url in pages_to_check:
            try:
                response = await page.goto(url, timeout=5000, wait_until="domcontentloaded")
                if response and response.status < 400:
                    forms = await page.locator('form, input[type="email"], textarea').count()
                    if forms > 0:
                        total_forms += forms
                        pages_with_forms.append(url)
                        logger.info(f"  Found {forms} forms on {url}")
            except Exception as e:
                logger.debug(f"  Could not check {url}: {e}")
                continue

        status = "PASS" if total_forms > 0 else "INFO"

        results.append({
            "test": "Forms",
            "status": status,
            "total_forms_found": total_forms,
            "pages_checked": len(pages_to_check),
            "pages_with_forms": len(pages_with_forms),
            "form_pages": pages_with_forms,
            "timestamp": datetime.now().isoformat()
        })

        logger.info(f"✓ Found {total_forms} forms on {len(pages_with_forms)} pages")

    except Exception as e:
        results.append({
            "test": "Forms",
            "status": "FAIL",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        })
        logger.error(f"✗ Form testing failed: {e}")