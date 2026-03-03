# Scrapeak Recipes

Common patterns for working with the Scrapeak Zillow API.

**Prerequisites**: A Scrapeak API key. Sign up at [scrapeak.com/zillow-scraper](https://www.scrapeak.com/zillow-scraper/?ref=ariel) — free tier gives 1,000 credits (100 API calls), no credit card required.

---

## Recipe 1: Search Listings for a City

Fetch for-sale listings and build a dataset.

```python
from scrapeak import ScrapeakClient
from scrapeak.url_builder import build_search_url

client = ScrapeakClient(api_key="...")

# Resolve city
locations = client.get_location("Tampa, FL")
city = next(loc for loc in locations if loc.region_type == "city")

# Fetch listings (up to 41 per page)
url = build_search_url(city)
listing_response = client.get_listings(url)

for prop in listing_response.properties:
    print(f"{prop.address} — ${prop.price:,.0f} — {prop.beds}bd/{prop.baths}ba")
```

**API calls**: 2 (1 location + 1 listing)

---

## Recipe 2: Get Details for a Specific Property

Look up full property data by Zillow Property ID.

```python
from scrapeak import ScrapeakClient

client = ScrapeakClient(api_key="...")
detail = client.get_property(zpid=12355600)

print(f"Address: {detail.address}")
print(f"Price: ${detail.price:,}")
print(f"Year built: {detail.year_built}")
print(f"Lot size: {detail.lot_size}")
print(f"HOA: ${detail.monthly_hoa_fee}/mo" if detail.monthly_hoa_fee else "No HOA")
print(f"Tax rate: {detail.property_tax_rate}%")
```

**API calls**: 1

---

## Recipe 3: Find ZPID by Street Address

When you have an address but need the Zillow Property ID.

```python
from scrapeak import ScrapeakClient

client = ScrapeakClient(api_key="...")
results = client.get_zpid_by_address(
    street="112 Forest Ave",
    city="Richmond",
    state="VA",
    zipcode="23223",
)

for r in results:
    print(f"zpid={r.zpid} — {r.url}")
```

**API calls**: 1

---

## Recipe 4: Multi-Page Listing Scrape

Fetch more than 41 listings by paginating.

```python
from scrapeak import ScrapeakClient
from scrapeak.url_builder import build_search_url

client = ScrapeakClient(api_key="...")

locations = client.get_location("Dallas, TX")
city = next(loc for loc in locations if loc.region_type == "city")

all_properties = []
for page in range(1, 4):  # pages 1-3 = up to 123 listings
    url = build_search_url(city, page=page)
    response = client.get_listings(url)
    all_properties.extend(response.properties)
    if page >= response.total_pages:
        break

print(f"Fetched {len(all_properties)} properties across {page} pages")
```

**API calls**: 1 location + N listing pages

---

## Recipe 5: Export Listings to CSV

Convert listing data to a pandas DataFrame and export.

```python
import pandas as pd
from scrapeak import ScrapeakClient
from scrapeak.url_builder import build_search_url

client = ScrapeakClient(api_key="...")
locations = client.get_location("Tampa, FL")
city = next(loc for loc in locations if loc.region_type == "city")
url = build_search_url(city)
listings = client.get_listings(url)

# Build DataFrame from typed fields
records = [
    {
        "zpid": p.zpid,
        "address": p.address,
        "price": p.price,
        "beds": p.beds,
        "baths": p.baths,
        "sqft": p.living_area,
        "home_type": p.home_type,
        "zestimate": p.zestimate,
        "rent_zestimate": p.rent_zestimate,
        "days_on_zillow": p.days_on_zillow,
    }
    for p in listings.properties
]
df = pd.DataFrame(records)
df.to_csv("listings.csv", index=False)
print(f"Exported {len(df)} properties")
```

**API calls**: 2

---

## Recipe 6: Access Full API Response via `raw`

The typed fields cover the most common data points. For everything else, use the `raw` dict on any model.

```python
prop = listings.properties[0]

# Typed access (convenient)
print(prop.price, prop.beds, prop.home_type)

# Raw access (everything Zillow returns)
home_info = prop.raw.get("hdpData", {}).get("homeInfo", {})
print(home_info.get("taxAssessedValue"))
print(home_info.get("lotAreaValue"))
print(home_info.get("brokerName"))
print(prop.raw.get("listing_sub_type"))
print(prop.raw.get("carouselPhotos"))
```

---

## Recipe 7: Filter by Property Type or Price Range

Apply filters after fetching listings.

```python
# Filter to single-family homes under $300K
filtered = [
    p for p in listing_response.properties
    if p.home_type == "SINGLE_FAMILY"
    and p.price <= 300_000
]
```

For server-side price filtering, modify `filterState` in `build_search_query_state()`:

```python
from scrapeak.url_builder import build_search_query_state

# Add price range to filterState
state = build_search_query_state(region_id=41176, region_type_numeric=6, lat=27.97, lng=-82.47)
state["filterState"]["price"] = {"min": 100000, "max": 300000}
```

---

## Recipe 8: Stale / At-Risk Listings (Expired Listing Proxy)

Identify active listings that have been sitting on the market for a long time — the real estate investor proxy for "about to expire." True expired listings (MLS contract ended without a sale) are removed from Zillow and cannot be searched.

```python
from scrapeak import ScrapeakClient
from scrapeak.url_builder import build_search_url
import pandas as pd

client = ScrapeakClient(api_key="...")

# Resolve city
locations = client.get_location("Tampa, FL")
city = next(loc for loc in locations if loc.region_type == "city")

# Filter: active listings on market 90+ days, sorted newest-change first
url = build_search_url(
    city,
    filter_state={
        "daysOnMarket": {"min": 90},
        "sortSelection": {"value": "mostrecentchange"},
    },
)
response = client.get_listings(url)

# Build a lead sheet
records = [
    {
        "zpid": p.zpid,
        "address": p.address,
        "price": p.price,
        "days_on_market": p.days_on_zillow,
        "beds": p.beds,
        "baths": p.baths,
        "home_type": p.home_type,
        "zestimate": p.zestimate,
    }
    for p in response.properties
    if p.days_on_zillow and p.days_on_zillow >= 90
]
df = pd.DataFrame(records).sort_values("days_on_market", ascending=False)
df.to_csv("stale_listings.csv", index=False)
print(f"Found {len(df)} stale listings (90+ days on market)")
```

**API calls**: 2 (1 location + 1 listing)

**Notes**:
- Server-side `daysOnMarket` filter may return some listings just below the threshold due to Zillow's pagination; the post-filter on `p.days_on_zillow` removes those.
- Increase the threshold (120, 180 days) for markets with high inventory to narrow to the most motivated sellers.
- Paginate (see Recipe 4) to collect all stale listings across a full market.
- Call `/property` (Recipe 2) on leads you want to pursue for owner contact details, tax history, and lot info.

---

## Tips

- **Minimize API calls**: The `/listing` endpoint returns most property fields. Only call `/property` when you need deeper data (tax info, lot size, description, etc.).
- **Zillow's page cap**: Max 41 listings per page. Use pagination for more, or `/priceChunks` for full market scrapes.
- **Data gaps**: Some fields may be `None` for certain properties — Zillow doesn't have data for everything. Handle missing values in your analysis.
- **Use `raw` freely**: The typed fields are a convenience layer. The `raw` dict on every model gives you the complete API response.
