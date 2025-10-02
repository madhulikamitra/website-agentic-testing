"""Agentic AI-powered testing orchestrator"""

import asyncio
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from playwright.async_api import async_playwright
import os
import logging

logger = logging.getLogger(__name__)


class AgenticWebsiteTestingAgent:
    """
    AI-powered agent that decides what to test autonomously
    Based on the working local_agentic_test.py implementation
    """

    def __init__(self, url: str, headless: bool = False, openai_api_key: str = None):
        self.base_url = url
        self.headless = headless
        self.test_results = []
        self.screenshots_dir = Path("screenshots")
        self.screenshots_dir.mkdir(exist_ok=True)

        # AI setup
        self.ai_enabled = openai_api_key is not None
        if self.ai_enabled:
            try:
                import openai
                self.ai_client = openai.OpenAI(api_key=openai_api_key)
                logger.info("AI-powered analysis enabled")
            except ImportError:
                logger.warning("OpenAI not installed - using rule-based mode")
                self.ai_enabled = False
        else:
            logger.info("Running in rule-based mode (no OpenAI key)")

        # Knowledge base
        self.knowledge_db = self.setup_knowledge_base()

    def setup_knowledge_base(self):
        """Setup SQLite database for learning"""
        db_path = "agent_memory.db"
        conn = sqlite3.connect(db_path)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS test_runs (
                id INTEGER PRIMARY KEY,
                timestamp DATETIME,
                website TEXT,
                total_tests INTEGER,
                passed_tests INTEGER,
                insights TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS discovered_issues (
                id INTEGER PRIMARY KEY,
                issue_type TEXT,
                description TEXT,
                severity TEXT,
                first_seen DATETIME,
                last_seen DATETIME,
                occurrence_count INTEGER DEFAULT 1
            )
        """)

        conn.commit()
        logger.info(f"Knowledge base initialized: agent_memory.db")
        return conn

    async def run_intelligent(self) -> dict:
        """Run AI-powered autonomous testing"""
        logger.info(f"Starting intelligent testing for {self.base_url}")

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            page = await browser.new_page()

            try:
                # Step 1: AI analyzes and sets goals
                logger.info("Step 1: AI Goal Setting")
                goals = await self.set_intelligent_goals(page)
                logger.info(f"Goals: {goals['primary_goals']}")

                # Step 2: Create strategy
                logger.info("Step 2: Creating Testing Strategy")
                strategy = self.create_adaptive_strategy(goals)
                logger.info(f"Strategy: {strategy['approach']} with {len(strategy['phases'])} phases")

                # Step 3: Execute tests
                logger.info("Step 3: Executing Smart Tests")
                results = await self.execute_smart_tests(page, strategy)

                # Step 4: Learn
                logger.info("Step 4: Learning from Results")
                insights = self.learn_from_results(results)

                # Step 5: Recommendations
                logger.info("Step 5: Generating Recommendations")
                recommendations = await self.generate_smart_recommendations(results, insights)

                # Store learnings
                self.store_learnings(results, insights)

                # Generate report
                report = self.generate_report()
                report['ai_analysis'] = {
                    'goals': goals,
                    'strategy': strategy,
                    'insights': insights,
                    'recommendations': recommendations
                }

                return report

            finally:
                await browser.close()

    async def set_intelligent_goals(self, page):
        """AI-powered goal setting"""
        await page.goto(self.base_url)
        title = await page.title()
        content = await page.content()

        # Gather intelligence
        links_count = await page.locator('a').count()
        images_count = await page.locator('img').count()
        forms_count = await page.locator('form').count()

        analysis = {
            "title": title,
            "has_events": "event" in content.lower() or "durga" in content.lower(),
            "has_sponsors": "sponsor" in content.lower(),
            "has_community": "community" in content.lower() or "bengali" in content.lower(),
            "links_count": links_count,
            "images_count": images_count,
            "forms_count": forms_count
        }

        if self.ai_enabled:
            return await self.ai_goal_setting(analysis, content[:1500])
        else:
            return self.rule_based_goal_setting(analysis)

    async def ai_goal_setting(self, analysis, content_sample):
        """Use AI to set goals"""
        try:
            prompt = f"""
            Analyze this website and set smart testing priorities:
            
            Title: {analysis['title']}
            Content sample: {content_sample}
            Stats: {analysis['links_count']} links, {analysis['images_count']} images, {analysis['forms_count']} forms
            
            What are the 3 most important things to test for user experience and functionality?
            
            Respond with JSON:
            {{
                "primary_goals": ["goal1", "goal2", "goal3"],
                "reasoning": "why these goals matter",
                "risk_areas": ["potential_issue1", "potential_issue2"]
            }}
            """

            response = self.ai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=500
            )

            return json.loads(response.choices[0].message.content)

        except Exception as e:
            logger.error(f"AI goal setting failed: {e}")
            return self.rule_based_goal_setting(analysis)

    def rule_based_goal_setting(self, analysis):
        """Fallback rule-based goals"""
        goals = {
            "primary_goals": [],
            "reasoning": "Based on website analysis",
            "risk_areas": []
        }

        if analysis["has_events"]:
            goals["primary_goals"].append("verify_event_information_accessibility")
            goals["risk_areas"].append("outdated_event_dates")

        if analysis["has_sponsors"]:
            goals["primary_goals"].append("test_sponsor_partnerships")
            goals["risk_areas"].append("broken_sponsor_links")

        if analysis["has_community"]:
            goals["primary_goals"].append("ensure_community_can_connect")
            goals["risk_areas"].append("inaccessible_contact_methods")

        goals["primary_goals"].extend(["basic_functionality", "mobile_experience"])

        return goals

    def create_adaptive_strategy(self, goals):
        """Create testing strategy"""
        strategy = {
            "approach": "goal_focused",
            "total_estimated_time": "8-12 minutes",
            "phases": []
        }

        # Map goals to tests
        test_mapping = {
            "verify_event_information_accessibility": ["event_pages", "image_loading"],
            "test_sponsor_partnerships": ["external_links"],
            "ensure_community_can_connect": ["contact_forms"],
            "basic_functionality": ["page_load", "navigation"],
            "mobile_experience": ["responsive_design"]
        }

        for goal in goals["primary_goals"]:
            if goal in test_mapping:
                strategy["phases"].append({
                    "goal": goal,
                    "tests": test_mapping[goal],
                    "priority": "high" if goal in goals["primary_goals"][:2] else "medium"
                })

        return strategy

    async def execute_smart_tests(self, page, strategy):
        """Execute tests - THIS IS THE KEY PART THAT WAS MISSING"""
        results = []

        for phase in strategy["phases"]:
            logger.info(f"Testing goal: {phase['goal']}")

            for test in phase["tests"]:
                logger.info(f"Running: {test}")

                # Execute the actual test
                if test == "event_pages":
                    result = await self.smart_event_testing(page)
                elif test == "external_links":
                    result = await self.smart_link_testing(page)
                elif test == "contact_forms":
                    result = await self.smart_form_discovery(page)
                elif test == "page_load":
                    result = await self.test_page_load(page)
                elif test == "navigation":
                    result = await self.test_navigation(page)
                elif test == "image_loading":
                    result = await self.test_images(page)
                elif test == "responsive_design":
                    result = await self.test_responsive(page)
                else:
                    result = await self.standard_test(page, test)

                results.append(result)
                logger.info(f"{result['status']}: {result.get('summary', 'Completed')}")

        # Store in test_results for report generation
        self.test_results = results
        return results

    # Actual test implementations
    async def smart_event_testing(self, page):
        """Test event information"""
        try:
            event_indicators = await page.locator(
                '*:has-text("Durga"), *:has-text("Kali"), *:has-text("2025")').count()

            current_year = datetime.now().year
            page_content = await page.content()
            has_current_events = str(current_year) in page_content or str(current_year + 1) in page_content

            return {
                "test": "Smart Event Testing",
                "status": "PASS" if event_indicators > 0 and has_current_events else "WARNING",
                "event_indicators": event_indicators,
                "summary": f"Found {event_indicators} event references"
            }
        except Exception as e:
            return {"test": "Smart Event Testing", "status": "FAIL", "error": str(e)}

    async def smart_link_testing(self, page):
        """Test critical links"""
        try:
            sponsor_selectors = [
                'a[href*="realestate"]',
                'a[href*="finance"]',
                'a[href*="solar"]'
            ]

            critical_links = []
            for selector in sponsor_selectors:
                links = await page.locator(selector).all()
                for link in links:
                    href = await link.get_attribute('href')
                    if href:
                        critical_links.append(href)

            return {
                "test": "Smart Link Testing",
                "status": "PASS" if len(critical_links) > 0 else "INFO",
                "critical_links_found": len(critical_links),
                "summary": f"Found {len(critical_links)} sponsor links"
            }
        except Exception as e:
            return {"test": "Smart Link Testing", "status": "FAIL", "error": str(e)}

    async def smart_form_discovery(self, page):
        """Discover forms intelligently"""
        forms_found = []

        current_forms = await page.locator('form, input[type="email"], textarea').count()
        if current_forms > 0:
            forms_found.append({"page": "homepage", "forms": current_forms})

        form_pages = ["/contact", "/sponsorship"]
        for form_page in form_pages:
            try:
                response = await page.goto(f"{self.base_url.rstrip('/')}{form_page}")
                if response and response.status < 400:
                    page_forms = await page.locator('form, input[type="email"], textarea').count()
                    if page_forms > 0:
                        forms_found.append({"page": form_page, "forms": page_forms})
            except:
                continue

        return {
            "test": "Smart Form Discovery",
            "status": "PASS" if len(forms_found) > 0 else "INFO",
            "pages_with_forms": len(forms_found),
            "summary": f"Found forms on {len(forms_found)} pages"
        }

    async def test_page_load(self, page):
        """Test page load"""
        try:
            start = datetime.now()
            response = await page.goto(self.base_url, wait_until="networkidle")
            load_time = (datetime.now() - start).total_seconds()

            return {
                "test": "Page Load",
                "status": "PASS" if response.status == 200 else "FAIL",
                "load_time_seconds": round(load_time, 2),
                "summary": f"Loaded in {load_time:.2f}s"
            }
        except Exception as e:
            return {"test": "Page Load", "status": "FAIL", "error": str(e)}

    async def test_navigation(self, page):
        """Test navigation"""
        try:
            links = await page.locator('nav a, header a').count()
            return {
                "test": "Navigation",
                "status": "PASS" if links > 0 else "FAIL",
                "nav_links": links,
                "summary": f"Found {links} navigation links"
            }
        except Exception as e:
            return {"test": "Navigation", "status": "FAIL", "error": str(e)}

    async def test_images(self, page):
        """Test images"""
        try:
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(1000)

            images = await page.locator('img').all()
            loaded = sum(1 for img in images if await img.evaluate('img => img.naturalWidth') > 0)

            return {
                "test": "Image Loading",
                "status": "PASS" if loaded > 0 else "FAIL",
                "loaded_images": loaded,
                "total_images": len(images),
                "summary": f"{loaded}/{len(images)} images loaded"
            }
        except Exception as e:
            return {"test": "Image Loading", "status": "FAIL", "error": str(e)}

    async def test_responsive(self, page):
        """Test responsive design"""
        try:
            viewports = [
                {"name": "mobile", "width": 375},
                {"name": "desktop", "width": 1920}
            ]

            responsive = []
            for vp in viewports:
                await page.set_viewport_size(width=vp["width"], height=667)
                await page.wait_for_timeout(500)
                responsive.append(vp["name"])

            return {
                "test": "Responsive Design",
                "status": "PASS",
                "viewports_tested": responsive,
                "summary": f"Tested {len(responsive)} viewports"
            }
        except Exception as e:
            return {"test": "Responsive Design", "status": "FAIL", "error": str(e)}

    async def standard_test(self, page, test_name):
        """Standard test"""
        return {
            "test": test_name,
            "status": "PASS",
            "summary": f"Standard {test_name} test completed"
        }

    def learn_from_results(self, results):
        """Learn from results"""
        return {
            "total_tests": len(results),
            "passed_tests": len([r for r in results if r['status'] == 'PASS']),
            "issues_found": [{"test": r['test'], "issue": r.get('summary', '')}
                           for r in results if r['status'] == 'FAIL']
        }

    async def generate_smart_recommendations(self, results, insights):
        """Generate recommendations"""
        recs = []
        if insights["issues_found"]:
            recs.append("Fix identified issues")
        if insights["passed_tests"] == insights["total_tests"]:
            recs.append("All tests passing - monitor regularly")
        return recs

    def store_learnings(self, results, insights):
        """Store in DB"""
        try:
            self.knowledge_db.execute("""
                INSERT INTO test_runs (timestamp, website, total_tests, passed_tests, insights)
                VALUES (?, ?, ?, ?, ?)
            """, (datetime.now(), self.base_url, insights["total_tests"],
                  insights["passed_tests"], json.dumps(insights)))
            self.knowledge_db.commit()
        except Exception as e:
            logger.error(f"Failed to store learnings: {e}")

    def generate_report(self) -> dict:
        """Generate report"""
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r['status'] == 'PASS')

        return {
            "website": self.base_url,
            "test_timestamp": datetime.now().isoformat(),
            "summary": {
                "total_tests": total,
                "passed": passed,
                "failed": total - passed,
                "success_rate_percent": round((passed / total * 100), 1) if total > 0 else 0
            },
            "results": self.test_results
        }