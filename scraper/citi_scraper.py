"""Citi Institute web scraper."""
import time
import re
from typing import List, Dict, Optional
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from tqdm import tqdm

from utils.config import BASE_URL, REQUEST_DELAY, MAX_RETRIES, TIMEOUT


class CitiInsightScraper:
    """Scraper for Citi Institute insights."""

    def __init__(self):
        """Initialize the scraper."""
        self.base_url = BASE_URL
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        self.insights = []

    def _make_request(self, url: str, retries: int = MAX_RETRIES) -> Optional[requests.Response]:
        """Make HTTP request with retry logic."""
        for attempt in range(retries):
            try:
                response = self.session.get(url, timeout=TIMEOUT)
                response.raise_for_status()
                return response
            except requests.RequestException as e:
                print(f"Attempt {attempt + 1}/{retries} failed for {url}: {e}")
                if attempt < retries - 1:
                    time.sleep(REQUEST_DELAY * (attempt + 1))
                else:
                    print(f"Failed to fetch {url} after {retries} attempts")
                    return None
        return None

    def get_insight_urls(self) -> List[str]:
        """
        Discover insight URLs from the main Citi Institute page.
        
        Returns:
            List of insight URLs
        """
        print(f"Fetching main page: {self.base_url}")
        response = self._make_request(self.base_url)
        
        if not response:
            return []

        soup = BeautifulSoup(response.content, 'html.parser')
        insight_urls = set()

        # Find all links that point to insights
        for link in soup.find_all('a', href=True):
            href = link['href']
            
            # Convert relative URLs to absolute
            full_url = urljoin(self.base_url, href)
            
            # Filter for insight URLs (they follow pattern /global/insights/*)
            if '/global/insights/' in full_url and full_url != self.base_url:
                # Exclude certain pages
                if not any(exclude in full_url for exclude in ['/all', '/tags/', '#']):
                    insight_urls.add(full_url)

        print(f"Found {len(insight_urls)} unique insight URLs")
        return list(insight_urls)

    def scrape_insight(self, url: str) -> Optional[Dict]:
        """
        Scrape content from an individual insight page.
        
        Args:
            url: URL of the insight page
            
        Returns:
            Dictionary containing insight data or None if scraping fails
        """
        response = self._make_request(url)
        
        if not response:
            return None

        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract title
        title = None
        title_tag = soup.find('h1')
        if title_tag:
            title = title_tag.get_text(strip=True)
        
        # Extract meta description
        description = None
        meta_desc = soup.find('meta', attrs={'property': 'og:description'})
        if meta_desc:
            description = meta_desc.get('content', '').strip()
        
        # Extract main content
        content_parts = []
        
        # Look for main content areas
        main_content = soup.find('main') or soup.find('article') or soup.find('div', class_=re.compile('content|article|main', re.I))
        
        if main_content:
            # Extract paragraphs
            for p in main_content.find_all('p'):
                text = p.get_text(strip=True)
                if text and len(text) > 20:  # Filter out very short paragraphs
                    content_parts.append(text)
            
            # Extract headings with their context
            for heading in main_content.find_all(['h2', 'h3', 'h4']):
                heading_text = heading.get_text(strip=True)
                if heading_text:
                    content_parts.append(f"\n{heading_text}\n")
        
        content = '\n\n'.join(content_parts)
        
        # Extract key takeaways
        key_takeaways = []
        takeaways_section = soup.find(string=re.compile('Key Takeaways?', re.I))
        if takeaways_section:
            parent = takeaways_section.find_parent()
            if parent:
                # Look for numbered or bulleted lists
                for li in parent.find_all('li'):
                    takeaway = li.get_text(strip=True)
                    if takeaway:
                        key_takeaways.append(takeaway)
        
        # Extract tags/categories
        tags = []
        for link in soup.find_all('a', href=re.compile('/tags/')):
            tag = link.get_text(strip=True)
            if tag and tag not in tags:
                tags.append(tag)
        
        # Extract related stories
        related_stories = []
        related_section = soup.find(string=re.compile('Related Stories?', re.I))
        if related_section:
            parent = related_section.find_parent()
            if parent:
                for link in parent.find_all('a', href=True):
                    related_url = urljoin(url, link['href'])
                    related_title = link.get_text(strip=True)
                    if related_title and '/global/insights/' in related_url:
                        related_stories.append({
                            'title': related_title,
                            'url': related_url
                        })
        
        insight_data = {
            'url': url,
            'title': title or 'Untitled',
            'description': description or '',
            'content': content,
            'key_takeaways': key_takeaways,
            'tags': tags,
            'related_stories': related_stories
        }
        
        return insight_data

    def scrape_all(self, limit: Optional[int] = None, existing_urls: Optional[set] = None) -> List[Dict]:
        """
        Scrape all insights from Citi Institute.
        
        Args:
            limit: Optional limit on number of insights to scrape
            existing_urls: Optional set of URLs already in database (to skip)
            
        Returns:
            List of insight dictionaries
        """
        print("Starting Citi Institute scraper...")
        
        # Get all insight URLs
        urls = self.get_insight_urls()
        
        # Filter out existing URLs (deduplication)
        if existing_urls:
            original_count = len(urls)
            urls = [url for url in urls if url not in existing_urls]
            skipped = original_count - len(urls)
            if skipped > 0:
                print(f"⏭️  Skipping {skipped} already-scraped insights")
        
        if limit:
            urls = urls[:limit]
        
        print(f"Scraping {len(urls)} insights...")
        
        # Scrape each insight
        for url in tqdm(urls, desc="Scraping insights"):
            insight = self.scrape_insight(url)
            
            if insight:
                self.insights.append(insight)
                print(f"✓ Scraped: {insight['title'][:60]}...")
            else:
                print(f"✗ Failed to scrape: {url}")
            
            # Be polite - wait between requests
            time.sleep(REQUEST_DELAY)
        
        print(f"\nSuccessfully scraped {len(self.insights)} insights")
        return self.insights

    def save_to_json(self, filename: str = 'scraped_insights.json'):
        """Save scraped insights to JSON file."""
        import json
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.insights, f, indent=2, ensure_ascii=False)
        
        print(f"Saved {len(self.insights)} insights to {filename}")


if __name__ == "__main__":
    # Test the scraper
    scraper = CitiInsightScraper()
    insights = scraper.scrape_all(limit=5)  # Limit to 5 for testing
    
    if insights:
        print(f"\nSample insight:")
        print(f"Title: {insights[0]['title']}")
        print(f"Description: {insights[0]['description'][:100]}...")
        print(f"Content length: {len(insights[0]['content'])} characters")
        print(f"Key takeaways: {len(insights[0]['key_takeaways'])}")
        print(f"Tags: {insights[0]['tags']}")
