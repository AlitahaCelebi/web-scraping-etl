"""
Basic Web Scraper using BeautifulSoup
"""
import requests
from bs4 import BeautifulSoup
import pandas as pd
import logging
import time
from typing import List, Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WebScraper:
    """Simple web scraper for static content"""

    def __init__(self, base_url: str, delay: float = 1.0):
        self.base_url = base_url
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def fetch_page(self, url: str) -> BeautifulSoup:
        """
        Fetch and parse a web page

        Args:
            url: URL to fetch

        Returns:
            BeautifulSoup object
        """
        try:
            logger.info(f"Fetching: {url}")
            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            # Rate limiting
            time.sleep(self.delay)

            return BeautifulSoup(response.content, 'html.parser')

        except requests.RequestException as e:
            logger.error(f"Failed to fetch {url}: {str(e)}")
            return None

    def scrape_quotes(self) -> List[Dict]:
        """
        Example: Scrape quotes from quotes.toscrape.com

        Returns:
            List of scraped quotes
        """
        url = "http://quotes.toscrape.com/"
        soup = self.fetch_page(url)

        if not soup:
            return []

        quotes = []

        # Find all quote divs
        quote_divs = soup.find_all('div', class_='quote')

        for quote_div in quote_divs:
            try:
                text = quote_div.find('span', class_='text').get_text()
                author = quote_div.find('small', class_='author').get_text()
                tags = [tag.get_text() for tag in quote_div.find_all('a', class_='tag')]

                quotes.append({
                    'text': text,
                    'author': author,
                    'tags': ', '.join(tags)
                })

            except Exception as e:
                logger.warning(f"Failed to parse quote: {str(e)}")
                continue

        logger.info(f"Scraped {len(quotes)} quotes")
        return quotes

    def scrape_products(self, url: str) -> List[Dict]:
        """
        Generic product scraper

        Args:
            url: Product listing URL

        Returns:
            List of products
        """
        soup = self.fetch_page(url)

        if not soup:
            return []

        products = []

        # Example structure - adjust selectors based on actual site
        product_items = soup.find_all('div', class_='product')

        for item in product_items:
            try:
                name = item.find('h2').get_text().strip()
                price = item.find('span', class_='price').get_text().strip()

                products.append({
                    'name': name,
                    'price': price
                })

            except Exception as e:
                logger.warning(f"Failed to parse product: {str(e)}")
                continue

        return products

    def save_to_csv(self, data: List[Dict], filename: str):
        """
        Save scraped data to CSV

        Args:
            data: List of dictionaries
            filename: Output filename
        """
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False)
        logger.info(f"Saved {len(data)} records to {filename}")


def main():
    """Main scraping function"""
    scraper = WebScraper(base_url="http://quotes.toscrape.com/")

    # Scrape quotes
    quotes = scraper.scrape_quotes()

    # Save to CSV
    if quotes:
        scraper.save_to_csv(quotes, 'data/quotes.csv')

    logger.info("Scraping completed!")


if __name__ == "__main__":
    main()
