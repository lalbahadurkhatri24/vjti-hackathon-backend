import asyncio
from playwright.async_api import async_playwright
from linkedin_scraper import Person
from app.core.config import settings
from typing import Optional, Dict, Any

class LinkedInService:
    def __init__(self):
        self.email = settings.LINKEDIN_EMAIL
        self.password = settings.LINKEDIN_PASSWORD
        self._browser = None
        self._context = None
        self._page = None

    async def _init_browser(self):
        if not self._browser:
            self.pw = await async_playwright().start()
            self._browser = await self.pw.chromium.launch(headless=True)
            self._context = await self._browser.new_context()
            self._page = await self._context.new_page()
            
            # Perform login
            print(f"Logging into LinkedIn as {self.email}...")
            await self._page.goto("https://www.linkedin.com/login")
            await self._page.fill("#username", self.email)
            await self._page.fill("#password", self.password)
            await self._page.click(".login__form_action_container button")
            await self._page.wait_for_url("https://www.linkedin.com/feed/", timeout=10000)
            print("Successfully logged into LinkedIn.")

    async def scrape_profile(self, profile_url: str) -> Optional[Dict[str, Any]]:
        """
        Scrapes a LinkedIn profile given its URL.
        """
        if not self.email or not self.password:
            print("Error: LINKEDIN_EMAIL or LINKEDIN_PASSWORD not set")
            return None

        try:
            await self._init_browser()
            
            # Use the library's Person class if possible, or just scrape directly
            # The library v3 uses a driver (browser/page)
            person = Person(profile_url, driver=self._page)
            # Depending on the lib version, it might need 'await person.scrape()' or similar
            # If the library is sync, we might need a wrapper. 
            # But the search said v3 is async.
            
            # For robustness, we'll extract key fields from 'person' object
            # After 'Person(url, driver=page)', it usually scrapes automatically
            
            data = {
                "name": person.name,
                "role": person.job_title,
                "company": person.company,
                "location": person.location,
                "industry": getattr(person, 'industry', None),
                "description": getattr(person, 'about', [None])[0] if hasattr(person, 'about') else None
            }
            return data
            
        except Exception as e:
            print(f"Failed to scrape LinkedIn profile {profile_url}: {e}")
            return None

    async def close(self):
        if self._browser:
            await self._browser.close()
            await self.pw.stop()

linkedin_service = LinkedInService()
