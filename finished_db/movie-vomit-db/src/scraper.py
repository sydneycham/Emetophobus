"""
Movie scraper for DoesTheDogDie.com

Note: DoesTheDogDie.com now requires authentication to browse trigger lists.
This scraper can still access individual movie pages directly.
"""

import httpx
from bs4 import BeautifulSoup
import re
import time
from typing import Optional, Dict, List
import logging

logger = logging.getLogger(__name__)


def consolidate_timestamps(timestamps: List[str], tolerance_minutes: int = 3) -> List[str]:
    """
    Consolidate similar timestamps that are within tolerance_minutes of each other.
    
    Args:
        timestamps: List of timestamp strings in HH:MM:SS format
        tolerance_minutes: Minutes within which to consolidate timestamps
        
    Returns:
        Consolidated list of timestamps
    """
    if not timestamps:
        return []
    
    def time_to_seconds(time_str: str) -> int:
        """Convert HH:MM:SS to total seconds"""
        try:
            parts = time_str.split(':')
            if len(parts) == 3:
                h, m, s = map(int, parts)
                return h * 3600 + m * 60 + s
            elif len(parts) == 2:
                m, s = map(int, parts)
                return m * 60 + s
            else:
                return 0
        except:
            return 0
    
    def seconds_to_time(seconds: int) -> str:
        """Convert seconds back to HH:MM:SS"""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    # Convert to seconds and sort
    time_seconds = sorted([time_to_seconds(t) for t in timestamps])
    
    # Consolidate
    consolidated = []
    tolerance_seconds = tolerance_minutes * 60
    
    i = 0
    while i < len(time_seconds):
        current = time_seconds[i]
        consolidated.append(seconds_to_time(current))
        
        # Skip all times within tolerance
        i += 1
        while i < len(time_seconds) and (time_seconds[i] - current) <= tolerance_seconds:
            i += 1
    
    return consolidated


class MovieScraper:
    """Scraper for DoesTheDogDie.com movie pages"""
    
    def __init__(self):
        """Initialize the scraper with HTTP client"""
        self.base_url = "https://www.doesthedogdie.com"
        self.client = httpx.Client(
            http2=True,
            follow_redirects=True,
            headers={
                "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            }
        )
        logger.info("MovieScraper initialized")
    
    def scrape_movie(self, url: str) -> Optional[Dict]:
        """
        Scrape a single movie page
        
        Args:
            url: Full URL to the movie page
            
        Returns:
            Dictionary with movie data or None if failed
        """
        try:
            logger.info(f"Scraping: {url}")
            response = self.client.get(url)
            
            # Check if movie exists
            if response.status_code == 404:
                logger.warning(f"Movie not found (404): {url}")
                return None
            
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract title and year
            title = None
            year = None
            
            # Try <title> tag first
            title_tag = soup.find('title')
            if title_tag:
                title_text = title_tag.get_text(strip=True)
                title, year = self._extract_title_and_year(title_text)
            
            # Fallback to <h1> if needed
            if not title:
                h1_tag = soup.find('h1')
                if h1_tag:
                    title_text = h1_tag.get_text(strip=True)
                    title, year = self._extract_title_and_year(title_text)
            
            if not title:
                logger.warning(f"Could not extract title from {url}")
                return None
            
            # Check for vomit trigger with vote counting
            has_vomit = False
            timestamps = []
            
            # Look for vomit section with Yes/No votes
            # Format: "Yes (45) No (12)" or similar patterns
            
            yes_votes = 0
            no_votes = 0
            
            # Find all elements containing "vomit"
            vomit_elements = soup.find_all(text=re.compile(r'vomit', re.I))
            
            for vomit_elem in vomit_elements:
                # Get parent and nearby elements
                parent = vomit_elem.parent
                if not parent:
                    continue
                
                # Look in parent and nearby siblings for vote patterns
                # Get wider context - parent's parent and all siblings
                context_elem = parent.parent if parent.parent else parent
                search_area = context_elem.get_text() if context_elem else str(parent)
                
                # Primary pattern: "Yes (123)" or "No (456)"
                # This matches: Yes (45), yes(45), YES (45)
                yes_pattern = re.compile(r'yes\s*\((\d+)\)', re.I)
                no_pattern = re.compile(r'no\s*\((\d+)\)', re.I)
                
                yes_matches = yes_pattern.findall(search_area)
                no_matches = no_pattern.findall(search_area)
                
                if yes_matches:
                    # Take the maximum vote count found (in case multiple matches)
                    yes_votes = max(yes_votes, max(int(m) for m in yes_matches))
                if no_matches:
                    no_votes = max(no_votes, max(int(m) for m in no_matches))
                
                # If we found votes, no need to keep searching
                if yes_votes > 0 or no_votes > 0:
                    break
            
            # Fallback: Check for data attributes
            if yes_votes == 0 and no_votes == 0:
                for elem in soup.find_all(attrs={'data-yes': True}):
                    try:
                        yes_votes = max(yes_votes, int(elem.get('data-yes', 0)))
                    except:
                        pass
                
                for elem in soup.find_all(attrs={'data-no': True}):
                    try:
                        no_votes = max(no_votes, int(elem.get('data-no', 0)))
                    except:
                        pass
            
            # Determine if movie has vomit based on votes
            # Only mark as having vomit if Yes votes outnumber No votes
            if yes_votes > 0 or no_votes > 0:
                has_vomit = yes_votes > no_votes
                logger.debug(f"Vomit votes - Yes: {yes_votes}, No: {no_votes} -> Has vomit: {has_vomit}")
            else:
                # If no votes found, mark as no vomit (conservative approach)
                has_vomit = False
                logger.debug("No vote counts found for vomit trigger")
            
            # Extract timestamps only if has vomit
            if has_vomit:
                # Look for time patterns like 00:45:30 or 45:30
                time_pattern = re.compile(r'\b(\d{1,2}:\d{2}:\d{2}|\d{1,2}:\d{2})\b')
                
                for elem in soup.find_all(['p', 'div', 'span', 'li']):
                    text = elem.get_text()
                    if 'vomit' in text.lower():
                        matches = time_pattern.findall(text)
                        timestamps.extend(matches)
            
            # Consolidate timestamps
            if timestamps:
                timestamps = consolidate_timestamps(timestamps, tolerance_minutes=3)
            
            movie_data = {
                'title': title,
                'year': year,
                'url': url,
                'has_vomit': has_vomit,
                'timestamps': timestamps
            }
            
            logger.info(f"Successfully scraped: {title} ({year})")
            if timestamps:
                logger.info(f"  Timestamps: {', '.join(timestamps)}")
            
            return movie_data
            
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None
    
    def _extract_title_and_year(self, title_text: str) -> tuple:
        """Extract clean title and year from title text"""
        year = None
        
        # Common patterns for year extraction
        year_patterns = [
            r'\((?:Movie|Film|TV|Series),?\s*(\d{4})\)',  # (Movie, 2025) or (Movie 2025)
            r'\((\d{4})\)',  # (2025)
            r'\s*[–-]\s*(\d{4})',  # - 2025 or – 2025
            r'\b(19\d{2}|20\d{2})\b'  # Any 4-digit year 1900-2099
        ]
        
        for pattern in year_patterns:
            year_match = re.search(pattern, title_text)
            if year_match:
                year = int(year_match.group(1))
                break
        
        # Clean up title
        title_clean = re.sub(r'\s*\([^)]*\d{4}[^)]*\)', '', title_text)
        title_clean = re.sub(r'\s*\(\s*(?:Movie|Film|TV|Series)\s*\)', '', title_clean, flags=re.I)
        title_clean = re.sub(r'\s*[–-]\s*\d{4}', '', title_clean)
        title_clean = re.sub(r'\s*-\s*DoesTheDogDie\.com', '', title_clean, flags=re.I)
        title_clean = title_clean.strip()
        
        return title_clean, year
    
    def get_movie_urls_from_range(self, start_id: int = 1000000, end_id: int = 1000100) -> List[str]:
        """
        Generate movie URLs from a range of media IDs
        
        This is the recommended method since browsing trigger lists requires authentication.
        Note: Not all IDs will have valid movies.
        
        Args:
            start_id: Starting media ID (default 1000000 for recent movies)
            end_id: Ending media ID
            
        Returns:
            List of movie URLs to try
        """
        logger.info(f"Generating {end_id - start_id + 1} movie URLs from ID range {start_id} to {end_id}")
        urls = [f"{self.base_url}/media/{i}" for i in range(start_id, end_id + 1)]
        return urls
    
    def get_movie_urls_from_trigger_page(self, trigger_path: str = 'does-someone-vomit', max_urls: int = 100) -> List[str]:
        """
        Get movie URLs from a trigger page
        
        ⚠️ NOTE: This method requires authentication on DoesTheDogDie.com
        For now, use get_movie_urls_from_range() or provide direct URLs instead.
        
        Args:
            trigger_path: The trigger path (e.g., 'does-someone-vomit')
            max_urls: Maximum number of URLs to return
            
        Returns:
            List of movie URLs (empty if authentication required)
        """
        logger.warning("⚠️  DoesTheDogDie.com now requires login to browse trigger lists")
        logger.warning("⚠️  Use get_movie_urls_from_range() or provide direct movie URLs instead")
        logger.info(f"Attempting to fetch movie URLs from trigger page: {trigger_path}")
        
        try:
            url = f"{self.base_url}/{trigger_path}"
            response = self.client.get(url)
            
            # Check if redirected to login
            if '/login' in str(response.url):
                logger.error("❌ Site requires authentication - cannot access trigger lists")
                logger.info("💡 Alternative: Use get_movie_urls_from_range() to generate URLs by ID")
                return []
            
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find all links to movies
            links = soup.find_all('a', href=re.compile(r'/media/\d+'))
            
            movie_urls = []
            for link in links[:max_urls]:
                href = link.get('href')
                if href and '/media/' in href:
                    full_url = f"{self.base_url}{href}" if href.startswith('/') else href
                    if full_url not in movie_urls:
                        movie_urls.append(full_url)
            
            logger.info(f"Found {len(movie_urls)} movie URLs")
            return movie_urls
            
        except Exception as e:
            logger.error(f"Error fetching movie URLs: {e}")
            return []
    
    def close(self):
        """Close the HTTP client"""
        self.client.close()
        logger.info("MovieScraper client closed")
