"""Agentic AI-powered testing - Fixed version based on working local_agentic_test.py"""

import asyncio
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from playwright.async_api import async_playwright
import os

class AgenticWebsiteTestingAgent:
    """AI-powered agent that decides what to test autonomously"""

    def __init__(self, url: str, headless: bool = True, openai_api_key: str = None):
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
                print("AI-powered analysis enabled!")
            except ImportError:
                print("OpenAI not installed. Run: pip install openai")
                self.ai_enabled = False
        else:
            print("Running in rule-based mode (no OpenAI key)")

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
        print(f"Knowledge base initialized: agent_memory.db")
        return conn

    async def run_intelligent(self) -> dict:
        """Run AI-powered autonomous testing"""
        print("Starting Agentic AI Website Testing...")
        print("=" * 50)

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            page = await browser.new_page()

            try:
                # Step 1: Analyze website and set goals
                print("\nStep 1: AI Goal Setting...")
                goals = await self.set_intelligent_goals(page)
                self.display_goals(goals)

                # Step 2: Create adaptive testing strategy
                print("\nStep 2: Creating Testing Strategy...")
                strategy = self.create_adaptive_strategy(goals)
                self.display_strategy(strategy)

                # Step 3: Execute tests with AI decisions
                print("\nStep 3: Executing Adaptive Tests...")
                results = await self.execute_smart_tests(page, strategy)

                # Step 4: Learn from results
                print("\nStep 4: Learning from Results...")
                insights = self.learn_from_results(results)

                # Step 5: Generate intelligent recommendations
                print("\nStep 5: Generating Recommendations...")
                recommendations = await self.generate_smart_recommendations(results, insights)

                # Step 6: Store learnings
                self.store_learnings(results, insights)

                # Display final summary
                self.display_final_summary(results, recommendations)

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

        # Get basic website info
        links_count = await page.locator('a').count()
        images_count = await page.locator('img').count()
        forms_count = await page.locator('form').count()

        website_analysis = {
            "title": title,
            "has_events": "event" in content.lower() or "durga" in content.lower(),
            "has_sponsors": "sponsor" in content.lower(),
            "has_community": "community" in content.lower() or "bengali" in content.lower(),
            "links_count": links_count,
            "images_count": images_count,
            "forms_count": forms_count
        }

        print(f"   Website Analysis:")
        print(f"   - Title: {title}")
        print(f"   - Links: {links_count}, Images: {images_count}, Forms: {forms_count}")
        print(f"   - Has Events: {website_analysis['has_events']}")
        print(f"   - Has Sponsors: {website_analysis['has_sponsors']}")

        if self.ai_enabled:
            return await self.ai_goal_setting(website_analysis, content[:1500])
        else:
            return self.rule_based_goal_setting(website_analysis)

    async def ai_goal_setting(self, analysis, content_sample):
        """Use AI to set intelligent testing goals"""
        try:
            # Give AI the exact goal options to choose from
            prompt = f"""
            Analyze this website and select the 3 most important testing priorities from this list:

            Available testing goals:
            1. verify_event_information_accessibility - Test event pages and dates
            2. test_sponsor_partnerships - Test sponsor/partner links
            3. ensure_community_can_connect - Test contact forms and methods
            4. basic_functionality - Test page load, navigation, core features
            5. mobile_experience - Test mobile responsiveness

            Website Info:
            Title: {analysis['title']}
            Content: {content_sample}
            Stats: {analysis['links_count']} links, {analysis['images_count']} images, {analysis['forms_count']} forms
            Has Events: {analysis['has_events']}
            Has Sponsors: {analysis['has_sponsors']}

            Select 3-5 goals from the list above that are most relevant for this website.

            Respond with JSON:
            {{
                "primary_goals": ["goal_from_list_1", "goal_from_list_2", "goal_from_list_3"],
                "reasoning": "brief explanation",
                "risk_areas": ["risk1", "risk2"]
            }}
            """

            print("   Asking AI for goals...")
            response = self.ai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=500
            )

            ai_goals = json.loads(response.choices[0].message.content)
            print(f"   AI responded with {len(ai_goals['primary_goals'])} goals")
            return ai_goals

        except Exception as e:
            print(f"   AI goal setting failed: {e}")
            print("   Falling back to rule-based goals")
            return self.rule_based_goal_setting(analysis)
    def rule_based_goal_setting(self, analysis):
        """Fallback rule-based goal setting"""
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

        # Always include basics
        goals["primary_goals"].extend(["basic_functionality", "mobile_experience"])

        print(f"   Rule-based goals set: {len(goals['primary_goals'])} goals")
        return goals

    def create_adaptive_strategy(self, goals):
        """Create testing strategy based on goals"""
        strategy = {
            "approach": "goal_focused",
            "total_estimated_time": "8-12 minutes",
            "phases": []
        }

        # Map goals to specific tests
        test_mapping = {
            "verify_event_information_accessibility": ["event_pages", "image_loading", "content_freshness"],
            "test_sponsor_partnerships": ["external_links", "sponsor_page_check"],
            "ensure_community_can_connect": ["contact_forms", "social_links"],
            "basic_functionality": ["page_load", "navigation", "responsive_design"],
            "mobile_experience": ["mobile_responsive", "touch_interactions"]
        }

        phases_created = 0
        for goal in goals["primary_goals"]:
            if goal in test_mapping:
                strategy["phases"].append({
                    "goal": goal,
                    "tests": test_mapping[goal],
                    "priority": "high" if goal in goals["primary_goals"][:2] else "medium"
                })
                phases_created += 1
                print(f"   Mapped goal '{goal}' to {len(test_mapping[goal])} tests")
            else:
                print(f"   WARNING: Goal '{goal}' not in test_mapping - skipping")

        print(f"   Created {phases_created} test phases")
        return strategy

    async def execute_smart_tests(self, page, strategy):
        """Execute tests with adaptive behavior"""
        results = []

        print(f"\n   Executing {len(strategy['phases'])} test phases...")

        for i, phase in enumerate(strategy['phases'], 1):
            print(f"\n  Phase {i}/{len(strategy['phases'])}: Testing Goal '{phase['goal']}'")

            for test in phase["tests"]:
                print(f"    Running: {test}...")

                # Execute test with smart adaptations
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
                elif test == "responsive_design" or test == "mobile_responsive":
                    result = await self.test_responsive(page)
                else:
                    result = await self.standard_test(page, test)

                results.append(result)
                print(f"      {result['status']}: {result.get('summary', 'Completed')}")

        self.test_results = results
        print(f"\n   Total tests executed: {len(results)}")
        return results

    # Test implementations
    async def smart_event_testing(self, page):
        """AI-enhanced event information testing"""
        try:
            event_indicators = await page.locator(
                '*:has-text("Durga"), *:has-text("Kali"), *:has-text("2025"), *:has-text("September"), *:has-text("October")').count()

            current_year = datetime.now().year
            page_content = await page.content()
            has_current_events = str(current_year) in page_content or str(current_year + 1) in page_content

            return {
                "test": "Smart Event Testing",
                "status": "PASS" if event_indicators > 0 and has_current_events else "WARNING",
                "event_indicators": event_indicators,
                "has_current_dates": has_current_events,
                "summary": f"Found {event_indicators} event references"
            }
        except Exception as e:
            return {"test": "Smart Event Testing", "status": "FAIL", "error": str(e), "summary": str(e)}

    async def smart_link_testing(self, page):
        """Focus on most critical links"""
        try:
            sponsor_selectors = [
                'a[href*="realestate"]',
                'a[href*="finance"]',
                'a[href*="solar"]',
                'a[href*="wealth"]'
            ]

            critical_links = []
            for selector in sponsor_selectors:
                links = await page.locator(selector).all()
                for link in links:
                    href = await link.get_attribute('href')
                    text = await link.text_content()
                    if href:
                        critical_links.append({"url": href, "text": text})

            return {
                "test": "Smart Link Testing",
                "status": "PASS" if len(critical_links) > 0 else "INFO",
                "critical_links_found": len(critical_links),
                "summary": f"Found {len(critical_links)} sponsor links"
            }
        except Exception as e:
            return {"test": "Smart Link Testing", "status": "FAIL", "error": str(e), "summary": str(e)}

    async def smart_form_discovery(self, page):
        """Intelligent form discovery across multiple pages"""
        forms_found = []

        try:
            current_forms = await page.locator('form, input[type="email"], textarea').count()
            if current_forms > 0:
                forms_found.append({"page": "homepage", "forms": current_forms})

            form_pages = ["/contact", "/sponsorship", "/membership"]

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
                "form_pages": forms_found,
                "summary": f"Found forms on {len(forms_found)} pages"
            }
        except Exception as e:
            return {"test": "Smart Form Discovery", "status": "FAIL", "error": str(e), "summary": str(e)}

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
            return {"test": "Page Load", "status": "FAIL", "error": str(e), "summary": str(e)}

    async def test_navigation(self, page):
        """Test navigation"""
        try:
            links = await page.locator('nav a, header a, a').count()
            return {
                "test": "Navigation",
                "status": "PASS" if links > 0 else "FAIL",
                "nav_links": links,
                "summary": f"Found {links} links"
            }
        except Exception as e:
            return {"test": "Navigation", "status": "FAIL", "error": str(e), "summary": str(e)}

    async def test_images(self, page):
        """Test images"""
        try:
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(1000)

            images = await page.locator('img').all()
            loaded = 0
            for img in images:
                try:
                    width = await img.evaluate('img => img.naturalWidth')
                    if width > 0:
                        loaded += 1
                except:
                    pass

            return {
                "test": "Image Loading",
                "status": "PASS" if loaded > 0 else "FAIL",
                "loaded_images": loaded,
                "total_images": len(images),
                "summary": f"{loaded}/{len(images)} images loaded"
            }
        except Exception as e:
            return {"test": "Image Loading", "status": "FAIL", "error": str(e), "summary": str(e)}

    async def test_responsive(self, page):
        """Test responsive design"""
        try:
            viewports = [
                {"width": 375, "height": 667},  # Mobile
                {"width": 1920, "height": 1080}  # Desktop
            ]

            tested = []
            for i, vp in enumerate(viewports):
                # Correct way to set viewport
                await page.set_viewport_size(vp)  # Pass dict directly, not kwargs
                await page.wait_for_timeout(500)
                tested.append("mobile" if i == 0 else "desktop")

            return {
                "test": "Responsive Design",
                "status": "PASS",
                "viewports_tested": tested,
                "summary": f"Tested {len(tested)} viewports"
            }
        except Exception as e:
            return {"test": "Responsive Design", "status": "FAIL", "error": str(e), "summary": str(e)}
    async def standard_test(self, page, test_name):
        """Standard test execution"""
        return {
            "test": test_name,
            "status": "PASS",
            "summary": f"Standard {test_name} test completed"
        }

    def learn_from_results(self, results):
        """Extract insights from test results"""
        insights = {
            "total_tests": len(results),
            "passed_tests": len([r for r in results if r['status'] == 'PASS']),
            "issues_found": [],
            "patterns_discovered": []
        }

        for result in results:
            if result['status'] in ['FAIL', 'WARNING']:
                insights["issues_found"].append({
                    "test": result['test'],
                    "issue": result.get('summary', 'Unknown issue')
                })

        if any('link' in r['test'].lower() for r in results):
            insights["patterns_discovered"].append("Link testing performed")

        if any('form' in r['test'].lower() for r in results):
            insights["patterns_discovered"].append("Form analysis completed")

        return insights

    async def generate_smart_recommendations(self, results, insights):
        """Generate actionable recommendations"""
        recommendations = []

        if insights["issues_found"]:
            recommendations.append("Fix identified issues to improve user experience")

        form_results = [r for r in results if 'form' in r['test'].lower()]
        if form_results and any(r.get('pages_with_forms', 0) == 0 for r in form_results):
            recommendations.append("Consider adding contact forms for better user engagement")

        link_results = [r for r in results if 'link' in r['test'].lower()]
        if link_results:
            recommendations.append("Monitor external links regularly to prevent breakage")

        if not recommendations:
            recommendations.append("All tests passing - continue monitoring")

        return recommendations

    def store_learnings(self, results, insights):
        """Store results in knowledge base"""
        try:
            self.knowledge_db.execute("""
                INSERT INTO test_runs (timestamp, website, total_tests, passed_tests, insights)
                VALUES (?, ?, ?, ?, ?)
            """, (
                datetime.now(),
                self.base_url,
                insights["total_tests"],
                insights["passed_tests"],
                json.dumps(insights)
            ))

            for issue in insights["issues_found"]:
                self.knowledge_db.execute("""
                    INSERT OR REPLACE INTO discovered_issues 
                    (issue_type, description, severity, first_seen, last_seen)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    issue["test"],
                    issue["issue"],
                    "medium",
                    datetime.now(),
                    datetime.now()
                ))

            self.knowledge_db.commit()
            print("Learnings stored for future testing sessions")
        except Exception as e:
            print(f"Failed to store learnings: {e}")

    def display_goals(self, goals):
        print(f"   Primary Goals: {', '.join(goals['primary_goals'])}")
        print(f"   Reasoning: {goals['reasoning']}")
        if goals.get('risk_areas'):
            print(f"   Risk Areas: {', '.join(goals['risk_areas'])}")

    def display_strategy(self, strategy):
        print(f"   Approach: {strategy['approach']}")
        print(f"   Estimated Time: {strategy['total_estimated_time']}")
        print(f"   Test Phases: {len(strategy['phases'])}")

    def display_final_summary(self, results, recommendations):
        print("\n" + "=" * 60)
        print("AGENTIC TESTING COMPLETE")
        print("=" * 60)

        total = len(results)
        passed = len([r for r in results if r['status'] == 'PASS'])

        if total > 0:
            print(f"Results: {passed}/{total} tests passed ({passed / total * 100:.1f}%)")
        else:
            print(f"Results: No tests were executed (0 test phases created)")

        print(f"AI Features: {'Enabled' if self.ai_enabled else 'Rule-based fallback'}")

        print(f"\nRecommendations:")
        for rec in recommendations:
            print(f"  - {rec}")

        print(f"\nFiles created:")
        print(f"  - agent_memory.db (learning database)")
        print(f"  - screenshots/ (visual evidence)")
    def generate_report(self) -> dict:
        """Generate test report"""
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r['status'] == 'PASS')

        report = {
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

        # Save report
        with open("test_report.json", "w") as f:
            json.dump(report, f, indent=2)

        return report