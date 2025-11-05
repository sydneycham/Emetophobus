#!/usr/bin/env python3
"""
Debug script to examine vote detection on movies in your database
"""

import sys
from pathlib import Path
import re

# Add parent directory to path
parent_dir = Path(__file__).parent.parent
sys.path.insert(0, str(parent_dir))
sys.path.insert(0, str(parent_dir / 'src'))

from database import MovieDatabase
import config
import httpx
from bs4 import BeautifulSoup

def debug_movie_votes(url: str, title: str):
    """Debug vote detection for a specific movie"""
    
    print("="*70)
    print(f"DEBUGGING: {title}")
    print(f"URL: {url}")
    print("="*70)
    
    # Fetch the page
    client = httpx.Client(
        http2=True,
        follow_redirects=True,
        headers={
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        }
    )
    
    response = client.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    
    print("\n1. Looking for 'vomit' on the page:")
    vomit_elements = soup.find_all(text=re.compile(r'vomit', re.I))
    print(f"   Found {len(vomit_elements)} elements containing 'vomit'")
    
    for i, elem in enumerate(vomit_elements[:5], 1):
        print(f"\n   [{i}] Text: {elem.strip()[:100]}")
        parent = elem.parent
        if parent:
            print(f"       Parent: <{parent.name}> class={parent.get('class', 'None')}")
            # Get surrounding context (parent's parent and siblings)
            context = parent.parent if parent.parent else parent
            print(f"       Context: {context.get_text(strip=True)[:200]}")
    
    print("\n2. Looking for 'yes' and 'no' patterns:")
    yes_elements = soup.find_all(text=re.compile(r'\byes\b', re.I))
    no_elements = soup.find_all(text=re.compile(r'\bno\b', re.I))
    print(f"   Found {len(yes_elements)} 'yes' elements")
    print(f"   Found {len(no_elements)} 'no' elements")
    
    # Show first few
    for elem in yes_elements[:3]:
        parent = elem.parent
        if parent:
            print(f"   Yes context: {parent.get_text(strip=True)[:100]}")
    
    for elem in no_elements[:3]:
        parent = elem.parent
        if parent:
            print(f"   No context: {parent.get_text(strip=True)[:100]}")
    
    print("\n3. Looking for number patterns (potential vote counts):")
    # Find all numbers
    number_pattern = re.compile(r'\b\d+\b')
    
    # Look specifically around vomit sections
    for vomit_elem in vomit_elements[:3]:
        parent = vomit_elem.parent
        if parent:
            # Get parent's parent for more context
            context_elem = parent.parent if parent.parent else parent
            context_text = context_elem.get_text()
            
            # Find numbers in this context
            numbers = number_pattern.findall(context_text)
            if numbers:
                print(f"\n   Numbers near vomit: {numbers}")
                print(f"   Full context: {context_text[:300]}")
    
    print("\n4. Checking data attributes:")
    # Look for elements with data-* attributes that might contain votes
    for attr in ['data-yes', 'data-no', 'data-votes', 'data-count']:
        elements = soup.find_all(attrs={attr: True})
        if elements:
            print(f"\n   Found {len(elements)} elements with {attr}:")
            for elem in elements[:3]:
                print(f"      {elem.name}: {attr}={elem.get(attr)}")
    
    print("\n5. Raw HTML sample around 'vomit' (first occurrence):")
    text = response.text
    vomit_pos = text.lower().find('vomit')
    if vomit_pos > 0:
        sample = text[max(0, vomit_pos-500):vomit_pos+1000]
        print(sample)
    
    print("\n6. Looking for specific vote button/link patterns:")
    # Common patterns for vote buttons
    for pattern in ['vote', 'upvote', 'downvote', 'yes-vote', 'no-vote']:
        elements = soup.find_all(class_=re.compile(pattern, re.I))
        if elements:
            print(f"\n   Found {len(elements)} elements with class containing '{pattern}':")
            for elem in elements[:3]:
                print(f"      {elem.name}.{elem.get('class')}: {elem.get_text(strip=True)[:80]}")
    
    client.close()
    print("\n" + "="*70)


# Main execution
if __name__ == "__main__":
    db = MovieDatabase(str(config.DATABASE_PATH))
    
    # Get a few movies from the database
    db.cursor.execute('''
        SELECT id, title, url FROM movies 
        ORDER BY id DESC 
        LIMIT 3
    ''')
    
    movies = db.cursor.fetchall()
    
    print("\n" + "="*70)
    print("VOTE DETECTION DEBUGGING")
    print(f"Analyzing {len(movies)} recent movies from your database")
    print("="*70)
    
    for movie_id, title, url in movies:
        debug_movie_votes(url, title)
        print("\n\n")
        input("Press Enter to continue to next movie (or Ctrl+C to quit)...")
    
    db.close()
