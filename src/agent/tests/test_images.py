"""Image testing module"""

from datetime import datetime
from playwright.async_api import Page
import logging

logger = logging.getLogger(__name__)


async def test_images(page: Page, results: list):
    """Test image loading with lazy load support"""
    logger.info("Testing images...")

    try:
        # Scroll to trigger lazy loading
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await page.wait_for_timeout(2000)
        await page.evaluate("window.scrollTo(0, 0)")
        await page.wait_for_timeout(1000)

        # Progressive scroll
        page_height = await page.evaluate("document.body.scrollHeight")
        for step in range(5):
            scroll_pos = (page_height / 5) * step
            await page.evaluate(f"window.scrollTo(0, {scroll_pos})")
            await page.wait_for_timeout(800)

        # Check images
        images = await page.locator('img').all()
        total_images = len(images)
        loaded_images = 0

        for img in images:
            try:
                natural_width = await img.evaluate('img => img.naturalWidth')
                complete = await img.evaluate('img => img.complete')

                if (natural_width > 0) or (complete and natural_width > 0):
                    loaded_images += 1
            except:
                pass

        success_rate = (loaded_images / total_images * 100) if total_images > 0 else 0
        status = "PASS" if success_rate >= 70 else "FAIL"

        results.append({
            "test": "Images",
            "status": status,
            "total_images": total_images,
            "loaded_images": loaded_images,
            "success_rate_percent": round(success_rate, 1),
            "timestamp": datetime.now().isoformat()
        })

        logger.info(f"✓ {loaded_images}/{total_images} images loaded ({success_rate:.1f}%)")

    except Exception as e:
        results.append({
            "test": "Images",
            "status": "FAIL",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        })
        logger.error(f"✗ Image testing failed: {e}")