"""
Web Scraper for extracting content from web pages.

This module provides functionality to fetch and parse web documents,
extracting text content and structured data for analysis.
"""
import requests
from typing import Optional, Dict, List
from urllib.parse import urlparse
from bs4 import BeautifulSoup
import re


class WebScraper:
    """Scrape and extract content from web pages."""
    
    def __init__(self, timeout: int = 10):
        """
        Initialize the web scraper.
        
        Args:
            timeout: Request timeout in seconds (default: 10)
        """
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def fetch_page(self, url: str) -> Optional[str]:
        """
        Fetch HTML content from a URL.
        
        Args:
            url: The URL to fetch
            
        Returns:
            HTML content as string or None if fetch fails
        """
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None
    
    def parse_html(self, html: str) -> Optional[BeautifulSoup]:
        """
        Parse HTML content using BeautifulSoup.
        
        Args:
            html: HTML content as string
            
        Returns:
            BeautifulSoup object or None if parsing fails
        """
        try:
            return BeautifulSoup(html, 'html.parser')
        except Exception as e:
            print(f"Error parsing HTML: {e}")
            return None
    
    def extract_text(self, soup: BeautifulSoup) -> str:
        """
        Extract clean text content from parsed HTML.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Cleaned text content
        """
        # Remove script and style elements
        for script in soup(['script', 'style', 'nav', 'footer', 'header']):
            script.decompose()
        
        # Get text and clean it
        text = soup.get_text(separator='\n')
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return text
    
    def extract_links(self, soup: BeautifulSoup, base_url: str = "") -> List[Dict[str, str]]:
        """
        Extract all links from parsed HTML.
        
        Args:
            soup: BeautifulSoup object
            base_url: Base URL for resolving relative links
            
        Returns:
            List of dictionaries with link information
        """
        links = []
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            text = link.get_text(strip=True)
            
            # Handle relative URLs
            if base_url and not href.startswith(('http://', 'https://', '//')):
                parsed_base = urlparse(base_url)
                if href.startswith('/'):
                    href = f"{parsed_base.scheme}://{parsed_base.netloc}{href}"
                else:
                    # Handle relative paths
                    base_path = parsed_base.path.rsplit('/', 1)[0]
                    href = f"{parsed_base.scheme}://{parsed_base.netloc}{base_path}/{href}"
            
            links.append({
                'url': href,
                'text': text
            })
        
        return links
    
    def extract_metadata(self, soup: BeautifulSoup) -> Dict[str, str]:
        """
        Extract metadata from HTML (title, meta tags, etc.).
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Dictionary of metadata
        """
        metadata = {}
        
        # Extract title
        title = soup.find('title')
        if title:
            metadata['title'] = title.get_text(strip=True)
        
        # Extract meta tags
        for meta in soup.find_all('meta'):
            name = meta.get('name') or meta.get('property')
            content = meta.get('content')
            
            if name and content:
                metadata[name] = content
        
        return metadata
    
    def extract_headings(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """
        Extract all headings (h1-h6) from parsed HTML in document order.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of dictionaries with heading level and text
        """
        headings = []
        
        # Find all headings in document order
        for heading in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            level = int(heading.name[1])  # Extract number from 'h1', 'h2', etc.
            headings.append({
                'level': level,
                'text': heading.get_text(strip=True)
            })
        
        return headings
    
    def scrape_page(self, url: str) -> Optional[Dict]:
        """
        Scrape a web page and extract all relevant information.
        
        Args:
            url: The URL to scrape
            
        Returns:
            Dictionary with extracted content or None if scraping fails
        """
        print(f"Scraping: {url}")
        
        # Fetch HTML
        html = self.fetch_page(url)
        if not html:
            return None
        
        # Parse HTML
        soup = self.parse_html(html)
        if not soup:
            return None
        
        # Extract all information
        result = {
            'url': url,
            'metadata': self.extract_metadata(soup),
            'headings': self.extract_headings(soup),
            'text': self.extract_text(soup),
            'links': self.extract_links(soup, url)
        }
        
        return result
    
    def search_text(self, content: Dict, query: str, case_sensitive: bool = False) -> List[str]:
        """
        Search for text patterns in scraped content.
        
        Args:
            content: Dictionary from scrape_page()
            query: Search query (supports regex)
            case_sensitive: Whether search is case-sensitive
            
        Returns:
            List of matching lines/paragraphs
        """
        if not content or 'text' not in content:
            return []
        
        text = content['text']
        flags = 0 if case_sensitive else re.IGNORECASE
        
        try:
            pattern = re.compile(query, flags)
            matches = []
            
            for line in text.split('\n'):
                if pattern.search(line):
                    matches.append(line.strip())
            
            return matches
        except re.error as e:
            print(f"Invalid regex pattern: {e}")
            return []
    
    def export_to_text(self, content: Dict, output_path: str) -> bool:
        """
        Export scraped content to a text file.
        
        Args:
            content: Dictionary from scrape_page()
            output_path: Path to output file
            
        Returns:
            True if export successful, False otherwise
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                # Write metadata
                f.write("=" * 80 + "\n")
                f.write("WEB PAGE CONTENT\n")
                f.write("=" * 80 + "\n\n")
                
                f.write(f"URL: {content['url']}\n")
                
                metadata = content.get('metadata', {})
                if metadata.get('title'):
                    f.write(f"Title: {metadata['title']}\n")
                
                f.write("\n" + "=" * 80 + "\n")
                f.write("CONTENT\n")
                f.write("=" * 80 + "\n\n")
                
                # Write main text
                f.write(content['text'])
                
                # Write headings section
                headings = content.get('headings', [])
                if headings:
                    f.write("\n\n" + "=" * 80 + "\n")
                    f.write("DOCUMENT STRUCTURE (HEADINGS)\n")
                    f.write("=" * 80 + "\n\n")
                    
                    for heading in headings:
                        indent = "  " * (heading['level'] - 1)
                        f.write(f"{indent}H{heading['level']}: {heading['text']}\n")
            
            return True
        except Exception as e:
            print(f"Error exporting to text: {e}")
            return False
