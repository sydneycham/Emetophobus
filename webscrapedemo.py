import httpx

# 1. we can use httpx directly:
response = httpx.get(url="https://web-scraping.dev/products")

# 2. or create a configurable client (recommended):
client = httpx.Client(
  http2=True, # enable http2 support
  follow_redirects=True,  # automatically follow redirects (status codes 30x)
  headers={
    "user-agent": "scrapfly academy",
  }
)
response = client.get(url="https://web-scraping.dev/products")

print(response.status_code)
# 200
print(response.text)
# <html>...</html>
