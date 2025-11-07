"""
Selenium Scraper for Dynamic Content
"""
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import pandas as pd
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SeleniumScraper:
    """Scraper for JavaScript-rendered content"""

    def __init__(self, headless: bool = True):
        self.driver = None
        self.headless = headless

    def setup_driver(self):
        """Setup Chrome WebDriver"""
        options = Options()

        if self.headless:
            options.add_argument('--headless')

        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('user-agent=Mozilla/5.0')

        self.driver = webdriver.Chrome(options=options)
        logger.info("WebDriver initialized")

    def scrape_dynamic_content(self, url: str) -> list:
        """
        Scrape content that requires JavaScript

        Args:
            url: URL to scrape

        Returns:
            List of scraped data
        """
        if not self.driver:
            self.setup_driver()

        try:
            logger.info(f"Loading: {url}")
            self.driver.get(url)

            # Wait for content to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            # Give time for JS to execute
            time.sleep(2)

            # Example: Extract data
            elements = self.driver.find_elements(By.CLASS_NAME, "item")

            data = []
            for element in elements:
                try:
                    data.append({
                        'text': element.text,
                        'href': element.get_attribute('href')
                    })
                except Exception as e:
                    logger.warning(f"Failed to extract element: {str(e)}")
                    continue

            logger.info(f"Scraped {len(data)} items")
            return data

        except Exception as e:
            logger.error(f"Scraping failed: {str(e)}")
            return []

    def close(self):
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            logger.info("WebDriver closed")


if __name__ == "__main__":
    scraper = SeleniumScraper(headless=True)

    try:
        # Example usage
        data = scraper.scrape_dynamic_content("https://example.com")

        if data:
            df = pd.DataFrame(data)
            df.to_csv('data/dynamic_content.csv', index=False)
            logger.info("Data saved successfully")

    finally:
        scraper.close()
