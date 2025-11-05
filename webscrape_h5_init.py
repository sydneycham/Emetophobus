import httpx
from bs4 import BeautifulSoup
import re

client = httpx.Client(
    http2=True,
    follow_redirects=True,
    headers={
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    }
)

response = client.get("https://www.doesthedogdie.com/media/1031561")
soup = BeautifulSoup(response.text, 'html.parser')

# Find the vomit section and extract timestamps
# This will depend on the HTML structure, but here are common approaches:

# Approach 1: Find div/section containing "vomit"
for element in soup.find_all(['div', 'section', 'li', 'span']):
    text = element.get_text()
    if 'vomit' in text.lower():
        # Look for timestamps in this element or its children
        timestamps = re.findall(r'\d+:\d+(?::\d+)?', text)
        if timestamps:
            print(f"Vomit section found!")
            print(f"Timestamps: {timestamps}")
            print(f"Full text: {text}\n")