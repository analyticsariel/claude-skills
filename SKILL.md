---
name: scrapeak-zillow
description: Search Zillow listings, get property details, and access structured real estate data using the Scrapeak API. Use this skill when the user asks about Zillow data, property listings, property details, or real estate data.
---

# Scrapeak Zillow API

Python client for accessing Zillow property data via the Scrapeak API. Search for-sale listings, get full property details, look up ZPIDs, and paginate through entire markets.

## When to Use This Skill

- User asks to search Zillow listings for a city or region
- User wants property details (price, beds/baths, tax data, lot size, etc.)
- User needs to look up a Zillow Property ID (zpid) by address
- User wants to scrape large datasets with price chunking
- User wants to build a dataset of properties for any kind of analysis

## Getting Started

### 1. Create a Scrapeak Account

Sign up at **[scrapeak.com/zillow-scraper](https://www.scrapeak.com/zillow-scraper/?ref=ariel)** — no credit card required.

### 2. Get Your API Key

Once registered, go to your **Dashboard** at `app.scrapeak.com`. Your API key is displayed on the dashboard homepage. Copy it.

### 3. Set Your API Key

Add it to your `.env` file:
```
SCRAPEAK_API_KEY=your_key_here
```

### Pricing & Credits

Every API call costs **10 credits**, regardless of endpoint.

| Plan         | Price     | Credits     | Rate Limit       |
|--------------|-----------|-------------|------------------|
| **Starter**  | Free      | 1,000       | 1 req/sec        |
| Professional | $99/mo    | 500,000     | 2 req/sec        |
| Start up     | $249/mo   | 1,500,000   | 3 req/sec        |
| Business     | $449/mo   | 5,000,000   | 4 req/sec        |

The free Starter plan gives you **100 API calls** — enough to test any workflow end-to-end.

Full pricing: [scrapeak.com/zillow-scraper](https://www.scrapeak.com/zillow-scraper/?ref=ariel)

## Quick Start

```python
from scrapeak import ScrapeakClient
from scrapeak.url_builder import build_search_url

client = ScrapeakClient(api_key="...")

# Search a city
locations = client.get_location("Tampa, FL")
city = next(loc for loc in locations if loc.region_type == "city")

# Get listings (up to 41 per page)
url = build_search_url(city)
listings = client.get_listings(url)

# Each listing includes: zpid, price, address, beds, baths, sqft, and more
for prop in listings.properties:
    print(f"{prop.address} — ${prop.price:,.0f} — {prop.beds}bd/{prop.baths}ba")
```

## Installation

```bash
# From the repo root (local dev):
pip install -e skills/scrapeak-zillow/

# OR if you copied just this folder:
pip install -e .
```

This installs the `scrapeak` Python package, which provides `ScrapeakClient`, data models, and URL builder.

## Reference Files

- [api-reference.md](api-reference.md) — all 5 API endpoints with parameters, responses, and credit costs
- [client-reference.md](client-reference.md) — Python `ScrapeakClient` class methods and data models
- [recipes.md](recipes.md) — common use case patterns and code examples
