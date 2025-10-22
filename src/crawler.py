"""
Product Hunt crawler - supports both API and web scraping
"""
import os
import logging
import requests
import time
from datetime import datetime, timedelta
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class ProductHuntCrawler:
    """Crawler for Product Hunt top products"""

    def __init__(self, api_key=None, api_secret=None):
        """
        Initialize crawler

        Args:
            api_key: Product Hunt API key (optional)
            api_secret: Product Hunt API secret (optional)
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.access_token = None
        self.base_url = "https://www.producthunt.com"
        self.api_url = "https://api.producthunt.com/v2/api/graphql"

    def get_access_token(self):
        """
        Get OAuth access token for Product Hunt API

        Returns:
            Access token string or None
        """
        if not self.api_key or not self.api_secret:
            logger.warning("API credentials not provided, will use web scraping")
            return None

        try:
            url = "https://api.producthunt.com/v2/oauth/token"
            data = {
                "client_id": self.api_key,
                "client_secret": self.api_secret,
                "grant_type": "client_credentials"
            }

            response = requests.post(url, data=data)
            response.raise_for_status()

            self.access_token = response.json().get('access_token')
            logger.info("Successfully obtained API access token")
            return self.access_token

        except Exception as e:
            logger.error(f"Failed to get access token: {e}")
            return None

    def fetch_top_products_api(self, date=None, limit=10):
        """
        Fetch top products using Product Hunt GraphQL API

        Args:
            date: Date string in YYYY-MM-DD format (default: today)
            limit: Number of products to fetch (default: 10)

        Returns:
            List of product dictionaries
        """
        if not self.access_token:
            if not self.get_access_token():
                logger.warning("Cannot use API without access token, falling back to web scraping")
                return self.fetch_top_products_web(date, limit)

        try:
            if not date:
                date = datetime.now().strftime('%Y-%m-%d')

            # GraphQL query for posts
            query = """
            query GetPosts($postedAfter: DateTime!, $postedBefore: DateTime!) {
                posts(order: VOTES, postedAfter: $postedAfter, postedBefore: $postedBefore, first: %d) {
                    edges {
                        node {
                            id
                            name
                            tagline
                            description
                            votesCount
                            url
                            thumbnail {
                                url
                            }
                            featuredAt
                        }
                    }
                }
            }
            """ % limit

            # Date range for the query
            posted_after = f"{date}T00:00:00Z"
            posted_before = (datetime.strptime(date, '%Y-%m-%d') + timedelta(days=1)).strftime('%Y-%m-%dT00:00:00Z')

            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }

            payload = {
                "query": query,
                "variables": {
                    "postedAfter": posted_after,
                    "postedBefore": posted_before
                }
            }

            response = requests.post(self.api_url, json=payload, headers=headers)
            response.raise_for_status()

            data = response.json()

            products = []
            if 'data' in data and 'posts' in data['data']:
                edges = data['data']['posts']['edges']

                for idx, edge in enumerate(edges[:limit], 1):
                    node = edge['node']
                    product = {
                        'product_id': node['id'],
                        'name': node['name'],
                        'tagline': node.get('tagline', ''),
                        'description': node.get('description', ''),
                        'votes': node.get('votesCount', 0),
                        'url': node.get('url', ''),
                        'thumbnail_url': node.get('thumbnail', {}).get('url', '') if node.get('thumbnail') else '',
                        'featured_at': date,
                        'rank': idx
                    }
                    products.append(product)

                logger.info(f"Fetched {len(products)} products via API for {date}")
                return products
            else:
                logger.warning(f"No products found in API response: {data}")
                return []

        except Exception as e:
            logger.error(f"Error fetching products via API: {e}")
            logger.info("Falling back to web scraping")
            return self.fetch_top_products_web(date, limit)

    def fetch_top_products_web(self, date=None, limit=10):
        """
        Fetch top products by scraping Product Hunt website

        Args:
            date: Date string in YYYY-MM-DD format (default: today)
            limit: Number of products to fetch (default: 10)

        Returns:
            List of product dictionaries
        """
        try:
            if not date:
                date = datetime.now().strftime('%Y-%m-%d')

            # Always use leaderboard URL as it's more accessible
            year, month, day = date.split('-')
            url = f"{self.base_url}/leaderboard/daily/{year}/{int(month)}/{int(day)}"

            logger.info(f"Fetching products from: {url}")

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Cache-Control': 'max-age=0'
            }

            # Use session for better compatibility
            session = requests.Session()
            session.headers.update(headers)

            # Add a small delay to be respectful
            time.sleep(1)

            response = session.get(url, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'lxml')

            products = []

            # Try to find product cards (this selector may need adjustment based on actual HTML structure)
            # Product Hunt's structure may vary, so we'll try multiple approaches

            # Approach 1: Find all article/product containers
            product_items = soup.find_all('div', {'data-test': 'post-item'})[:limit]

            if not product_items:
                # Approach 2: Look for common patterns
                product_items = soup.select('article')[:limit]

            if not product_items:
                logger.warning("Could not find product items with standard selectors")
                # Try to extract any structured data
                product_items = soup.find_all('a', href=lambda x: x and '/posts/' in x)[:limit]

            if not product_items:
                logger.warning("No product items found in the page. Product Hunt may have updated their HTML structure or is blocking requests.")
                logger.info("Consider using Product Hunt API instead by providing API credentials in .env file")
                return []

            for idx, item in enumerate(product_items[:limit], 1):
                try:
                    # Extract product information
                    # Note: Selectors may need adjustment based on actual HTML
                    product_id = item.get('data-id', f'web_{idx}_{date}')

                    # Try to find product name
                    name_elem = item.find('h3') or item.find('h2') or item.find('strong')
                    name = name_elem.get_text(strip=True) if name_elem else f"Product {idx}"

                    # Try to find tagline
                    tagline_elem = item.find('p')
                    tagline = tagline_elem.get_text(strip=True) if tagline_elem else ''

                    # Try to find URL
                    url_elem = item.find('a', href=True)
                    product_url = url_elem['href'] if url_elem else ''
                    if product_url and not product_url.startswith('http'):
                        product_url = f"{self.base_url}{product_url}"

                    # Try to find thumbnail
                    img_elem = item.find('img')
                    thumbnail_url = img_elem.get('src', '') if img_elem else ''

                    # Try to find votes
                    votes = 0
                    votes_elem = item.find('span', text=lambda x: x and x.isdigit())
                    if votes_elem:
                        try:
                            votes = int(votes_elem.get_text(strip=True))
                        except:
                            pass

                    product = {
                        'product_id': product_id,
                        'name': name,
                        'tagline': tagline,
                        'description': '',
                        'votes': votes,
                        'url': product_url,
                        'thumbnail_url': thumbnail_url,
                        'featured_at': date,
                        'rank': idx
                    }

                    products.append(product)

                except Exception as e:
                    logger.warning(f"Error parsing product item {idx}: {e}")
                    continue

            logger.info(f"Scraped {len(products)} products from web for {date}")
            return products

        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 403:
                logger.error(f"Access forbidden (403). Product Hunt is blocking the request.")
                logger.error("Please use Product Hunt API by providing credentials in .env file:")
                logger.error("  PRODUCT_HUNT_API_KEY=your_api_key")
                logger.error("  PRODUCT_HUNT_API_SECRET=your_api_secret")
                logger.error("Get API credentials at: https://api.producthunt.com/v2/docs")
            else:
                logger.error(f"HTTP Error scraping products: {e}")
            return []
        except Exception as e:
            logger.error(f"Error scraping products from web: {e}")
            return []

    def fetch_top_products(self, date=None, limit=10):
        """
        Fetch top products (automatically choose API or web scraping)

        Args:
            date: Date string in YYYY-MM-DD format (default: today)
            limit: Number of products to fetch (default: 10)

        Returns:
            List of product dictionaries
        """
        if self.api_key and self.api_secret:
            logger.info("Using API method")
            return self.fetch_top_products_api(date, limit)
        else:
            logger.info("Using web scraping method")
            return self.fetch_top_products_web(date, limit)
