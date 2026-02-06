"""
Tests for WebScraper module.
"""
import pytest
from src.web_scraper import WebScraper
from bs4 import BeautifulSoup


class TestWebScraper:
    """Test cases for WebScraper class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.scraper = WebScraper(timeout=5)
    
    def test_parse_html(self):
        """Test HTML parsing."""
        html = """
        <html>
            <head><title>Test Page</title></head>
            <body>
                <h1>Main Heading</h1>
                <p>Test paragraph</p>
            </body>
        </html>
        """
        
        soup = self.scraper.parse_html(html)
        assert soup is not None
        assert soup.title.string == "Test Page"
    
    def test_extract_text(self):
        """Test text extraction."""
        html = """
        <html>
            <body>
                <h1>Heading</h1>
                <p>Paragraph 1</p>
                <p>Paragraph 2</p>
                <script>console.log('ignore');</script>
            </body>
        </html>
        """
        
        soup = BeautifulSoup(html, 'html.parser')
        text = self.scraper.extract_text(soup)
        
        assert "Heading" in text
        assert "Paragraph 1" in text
        assert "Paragraph 2" in text
        assert "console.log" not in text  # Scripts should be removed
    
    def test_extract_links(self):
        """Test link extraction."""
        html = """
        <html>
            <body>
                <a href="https://example.com">Example</a>
                <a href="/relative">Relative Link</a>
                <a href="page.html">Page</a>
            </body>
        </html>
        """
        
        soup = BeautifulSoup(html, 'html.parser')
        links = self.scraper.extract_links(soup, "https://test.com/path/")
        
        assert len(links) == 3
        assert links[0]['url'] == "https://example.com"
        assert links[0]['text'] == "Example"
        
        # Check relative URL resolution
        assert links[1]['url'] == "https://test.com/relative"
        assert links[2]['url'] == "https://test.com/path/page.html"
    
    def test_extract_metadata(self):
        """Test metadata extraction."""
        html = """
        <html>
            <head>
                <title>Test Title</title>
                <meta name="description" content="Test description">
                <meta property="og:title" content="OG Title">
            </head>
            <body></body>
        </html>
        """
        
        soup = BeautifulSoup(html, 'html.parser')
        metadata = self.scraper.extract_metadata(soup)
        
        assert metadata['title'] == "Test Title"
        assert metadata['description'] == "Test description"
        assert metadata['og:title'] == "OG Title"
    
    def test_extract_headings(self):
        """Test heading extraction."""
        html = """
        <html>
            <body>
                <h1>Main Title</h1>
                <h2>Subtitle 1</h2>
                <h3>Subsubtitle</h3>
                <h2>Subtitle 2</h2>
            </body>
        </html>
        """
        
        soup = BeautifulSoup(html, 'html.parser')
        headings = self.scraper.extract_headings(soup)
        
        assert len(headings) == 4
        assert headings[0] == {'level': 1, 'text': 'Main Title'}
        assert headings[1] == {'level': 2, 'text': 'Subtitle 1'}
        assert headings[2] == {'level': 3, 'text': 'Subsubtitle'}
        assert headings[3] == {'level': 2, 'text': 'Subtitle 2'}
    
    def test_search_text_basic(self):
        """Test basic text search."""
        content = {
            'text': 'Line 1\nLine with pattern\nLine 3\nAnother pattern line'
        }
        
        matches = self.scraper.search_text(content, 'pattern')
        
        assert len(matches) == 2
        assert 'Line with pattern' in matches
        assert 'Another pattern line' in matches
    
    def test_search_text_regex(self):
        """Test regex pattern search."""
        content = {
            'text': 'Email: test@example.com\nEmail: user@domain.org\nNo email here'
        }
        
        # Search for email pattern
        matches = self.scraper.search_text(content, r'\w+@\w+\.\w+')
        
        assert len(matches) == 2
        assert any('test@example.com' in m for m in matches)
        assert any('user@domain.org' in m for m in matches)
    
    def test_search_text_case_sensitive(self):
        """Test case-sensitive search."""
        content = {
            'text': 'Test line\ntest line\nTEST line'
        }
        
        # Case-insensitive (default)
        matches = self.scraper.search_text(content, 'test', case_sensitive=False)
        assert len(matches) == 3
        
        # Case-sensitive
        matches = self.scraper.search_text(content, 'test', case_sensitive=True)
        assert len(matches) == 1
        assert 'test line' in matches
    
    def test_export_to_text(self, tmp_path):
        """Test exporting content to text file."""
        content = {
            'url': 'https://example.com',
            'metadata': {
                'title': 'Test Page'
            },
            'text': 'This is the main content.\nWith multiple lines.',
            'headings': [
                {'level': 1, 'text': 'Main Heading'},
                {'level': 2, 'text': 'Subheading'}
            ]
        }
        
        output_file = tmp_path / "test_export.txt"
        result = self.scraper.export_to_text(content, str(output_file))
        
        assert result is True
        assert output_file.exists()
        
        # Verify content
        with open(output_file, 'r', encoding='utf-8') as f:
            exported_content = f.read()
        
        assert 'https://example.com' in exported_content
        assert 'Test Page' in exported_content
        assert 'This is the main content.' in exported_content
        assert 'Main Heading' in exported_content
        assert 'Subheading' in exported_content
