# Scrapeak Python Client Reference

Package: `scrapeak` — install with `pip install -e .` from inside this folder, or `pip install -e skills/scrapeak-zillow/` from the repo root.

Get your API key at **[scrapeak.com/zillow-scraper](https://www.scrapeak.com/zillow-scraper/?ref=ariel)** (free tier available, no credit card required).

---

## ScrapeakClient (`client.py`)

```python
from scrapeak import ScrapeakClient

client = ScrapeakClient(api_key="...")
```

### Methods

#### `get_location(query: str) -> list[LocationResult]`
Search for locations by name. Returns cities, neighborhoods, ZIP codes, addresses.

#### `get_listings(zillow_url: str) -> ListingResponse`
Fetch property listings from a constructed Zillow search URL. Use `build_search_url()` to create the URL.

#### `get_property(zpid: int) -> PropertyDetail`
Get full details for a single property by Zillow Property ID.

#### `get_zpid_by_address(street, city, state, zipcode=None) -> list[ZpidResult]`
Look up Zillow Property IDs by street address.

### Behavior
- Auth: API key injected automatically into every request
- Retries: Up to 3 retries with exponential backoff on HTTP 429
- Validation: Raises `ScrapeakAPIError` if `is_success` is false
- Timeout: 30 seconds per request

---

## Data Models (`models.py`)

All models include a **`raw: dict`** field containing the complete original API response. Use it to access any field not mapped to a named attribute — e.g., `prop.raw["hdpData"]["homeInfo"]["taxAssessedValue"]`.

### `LocationResult`
| Field       | Type  | Description |
|-------------|-------|-------------|
| `display`   | str   | Full display name ("Tampa, FL") |
| `region_id` | int   | Zillow region ID (needed for URL builder) |
| `region_type` | str | "city", "neighborhood", "county", "zipcode" |
| `city`      | str   | City name |
| `state`     | str   | State abbreviation |
| `county`    | str   | County name |
| `lat`       | float | Latitude |
| `lng`       | float | Longitude |

### `ListingProperty`
| Field            | Type        | Description |
|------------------|-------------|-------------|
| `zpid`           | int         | Zillow Property ID |
| `address`        | str         | Full formatted address |
| `street_address` | str         | Street only |
| `city`           | str         | City |
| `state`          | str         | State abbreviation |
| `zipcode`        | str         | ZIP code |
| `price`          | float       | Listing price |
| `beds`           | int         | Bedrooms |
| `baths`          | float       | Bathrooms |
| `living_area`    | float\|None | Square footage |
| `home_type`      | str         | "SINGLE_FAMILY", "CONDO", "TOWNHOUSE", etc. |
| `zestimate`      | int\|None   | Zillow value estimate |
| `rent_zestimate` | int\|None   | Zillow monthly rent estimate |
| `days_on_zillow` | int\|None   | Days listed |
| `detail_url`     | str         | Relative Zillow URL |

### `ListingResponse`
| Field               | Type                  | Description |
|---------------------|-----------------------|-------------|
| `total_result_count` | int                  | Total listings matching search |
| `total_pages`        | int                  | Total pages available |
| `properties`         | list[ListingProperty] | Up to 41 properties per page |

### `PropertyDetail`
| Field               | Type        | Description |
|---------------------|-------------|-------------|
| `zpid`              | int         | Zillow Property ID |
| `address`           | str         | Full address |
| `price`             | int         | Listing price |
| `rent_zestimate`    | int\|None   | Monthly rent estimate |
| `bedrooms`          | int         | Bedrooms |
| `bathrooms`         | float       | Bathrooms |
| `living_area`       | int\|None   | Square footage |
| `home_type`         | str         | Property type |
| `year_built`        | int\|None   | Year constructed |
| `lot_size`          | float\|None | Lot size |
| `monthly_hoa_fee`   | float\|None | Monthly HOA |
| `property_tax_rate` | float\|None | Tax rate |
| `zestimate`         | int\|None   | Zillow value estimate |
| `days_on_zillow`    | int\|None   | Days listed |
| `description`       | str\|None   | Listing description |

### `ZpidResult`
| Field | Type | Description |
|-------|------|-------------|
| `zpid` | str | Zillow Property ID |
| `url`  | str | Full Zillow property URL |

### `ScrapeakAPIError`
Exception raised on API failures (`is_success: false` or max retries exceeded).

---

## URL Builder (`url_builder.py`)

### `build_search_url(location: LocationResult, page: int = 1) -> str`
Build a full Zillow for-sale search URL from a `LocationResult`. This is the main entry point — it handles slug construction, region type mapping, map bounds, and `searchQueryState` encoding.

### `build_search_query_state(region_id, region_type_numeric, lat, lng, page=1) -> dict`
Build the raw `searchQueryState` JSON. Includes `mapBounds` (required by Zillow) and `filterState`.

### `build_map_bounds(lat, lng, offset=0.3) -> dict`
Build a geographic bounding box. Default offset of 0.3 degrees (~20 miles) works for most cities.

### `build_city_slug(city, state) -> str`
Convert "Tampa", "FL" to "tampa-fl" for Zillow URL paths.

### Region Type Mapping
| Zillow String | Numeric Code |
|---------------|-------------|
| city          | 6           |
| county        | 4           |
| neighborhood  | 7           |
| state         | 2           |
| zipcode       | 3           |

