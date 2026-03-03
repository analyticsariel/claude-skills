# Scrapeak Zillow API Reference

Base URL: `https://app.scrapeak.com/v1/scrapers/zillow`

All endpoints require `api_key` as a query parameter. Get your API key by signing up at **[scrapeak.com/zillow-scraper](https://www.scrapeak.com/zillow-scraper/?ref=ariel)** (free tier: 1,000 credits, no credit card required).

Every endpoint costs **10 credits** per call. Full docs: [scrapeak.com/zillow-scraper](https://www.scrapeak.com/zillow-scraper/?ref=ariel)

---

## 1. `/locationSuggestions` — Location Search

Resolve a city, neighborhood, ZIP, or address into a Zillow region ID.

| Parameter | Type   | Required | Description |
|-----------|--------|----------|-------------|
| `api_key` | string | yes      | Your Scrapeak API key |
| `q`       | string | yes      | Search query (e.g. "Tampa, FL", "23223", "112 Forest Ave") |

**Returns**: Array of location results with `regionId`, `regionType`, `lat`, `lng`.

```json
{
  "results": [
    {
      "display": "Tampa, FL",
      "resultType": "Region",
      "metaData": {
        "regionId": 41176,
        "regionType": "city",
        "city": "Tampa",
        "county": "Hillsborough County",
        "state": "FL",
        "lat": 27.978,
        "lng": -82.472
      }
    }
  ]
}
```

**Typical use**: First call in any workflow. Provides the `regionId` needed for `/listing`.

---

## 2. `/listing` — Search Listings

Fetch for-sale (or rental) listings from a Zillow search URL.

| Parameter | Type   | Required | Description |
|-----------|--------|----------|-------------|
| `api_key` | string | yes      | Your Scrapeak API key |
| `url`     | string | yes      | Full Zillow URL with `searchQueryState` parameter |

**Returns**: Up to 41 listings per page inside `data.cat1.searchResults.listResults`.

Each listing includes:
- `zpid`, `address`, `price`/`unformattedPrice`, `beds`, `baths`, `area`
- `hdpData.homeInfo` — `zestimate`, `rentZestimate`, `homeType`, `daysOnZillow`, `livingArea`, `taxAssessedValue`, and more
- `detailUrl` — **full** Zillow property page URL (e.g. `https://www.zillow.com/homedetails/...`)
- Full response preserved in `raw` field for access to all Zillow data

Pagination info in `data.cat1.searchList`: `totalResultCount`, `totalPages`, `resultsPerPage` (41).

### Confirmed Raw Fields (validated against real API responses)

Accessed via `prop.raw[...]` on a `ListingProperty`:

| Path | Type | Example |
|------|------|---------|
| `marketingStatusSimplifiedCd` | str | `"For Sale by Owner"` |
| `statusText` | str | `"For sale by owner"` |
| `detailUrl` | str | Full URL: `"https://www.zillow.com/homedetails/..."` |
| `listing_sub_type.is_FSBO` | bool | `True` |
| `listing_sub_type.is_FSBA` | bool | `False` |
| `listing_sub_type.is_newHome` | bool | `False` |
| `listing_sub_type.is_foreclosure` | bool | `False` |
| `listing_sub_type.is_pending` | bool | `False` |
| `hdpData.homeInfo.taxAssessedValue` | float | `303314.0` |
| `hdpData.homeInfo.lotAreaValue` | float | `0.36` |
| `hdpData.homeInfo.lotAreaUnit` | str | `"acres"` |
| `hdpData.homeInfo.listing_sub_type.is_FSBO` | bool | `True` |
| `latLong.latitude` | float | `28.155607` |
| `latLong.longitude` | float | `-82.3997` |

**Note on `detailUrl`**: The listing endpoint returns a **full URL** (not relative). Do not prepend `https://www.zillow.com`.

**Critical**: The `searchQueryState` in the URL **must** include `mapBounds` and `isMapVisible: true` or Zillow returns 0 results. Use `url_builder.build_search_url()` to construct valid URLs — it handles `mapBounds`, `regionSelection`, and the correct `filterState` preset for each `listing_status` (`"for_sale"`, `"for_rent"`, `"sold"`).

### filterState Reference

Pass a `filter_state` dict to `build_search_url()` or `build_search_query_state()` to apply server-side filters. Keys are merged on top of the `listing_status` preset. Zillow uses short codes as keys — see table below.

**Range filters** — use `{"min": N}`, `{"max": N}`, or `{"min": N, "max": N}`:

| Key | Natural language | For sale | For rent | Notes |
|-----|-----------------|----------|----------|-------|
| `price` | purchase price (USD) | ✓ | — | e.g. `{"min": 150000, "max": 500000}` |
| `mp` | monthly payment / monthly rent (USD) | ✓ | ✓ | e.g. `{"min": 1300, "max": 3500}` |
| `beds` | bedrooms | ✓ | ✓ | e.g. `{"min": 2}` |
| `baths` | bathrooms | ✓ | ✓ | e.g. `{"min": 1}` |
| `sqft` | living area (sq ft) | ✓ | ✓ | e.g. `{"min": 1000}` |
| `lot` | lot size (sq ft) | ✓ | — | e.g. `{"min": 5000}` |
| `built` | year built | ✓ | ✓ | e.g. `{"min": 1990}` |
| `daysOnMarket` | days listed on Zillow | ✓ | ✓ | e.g. `{"min": 90}` (stale listings) |

**Sort options** — `sortSelection: {"value": "..."}`:

| Value | Meaning |
|-------|---------|
| `globalrelevanceex` | Default (relevance) |
| `days` | Newest listings first |
| `priced` | Price: high to low |
| `pricea` | Price: low to high |
| `mostrecentchange` | Recently changed |

**Listing type flags** — use `{"value": true/false}`. The `listing_status` preset sets these automatically; override only if needed:

| Key | Natural language | Default in preset |
|-----|-----------------|-------------------|
| `fr` | for rent | `true` in `for_rent` |
| `rs` | recently sold | `true` in `sold` |
| `fsba` | for sale by agent (MLS) | `false` in `for_rent`/`sold` |
| `fsbo` | for sale by owner (FSBO) | `false` in `for_rent`/`sold` |
| `nc` | new construction | `false` in `for_rent`/`sold` |
| `cmsn` | coming soon | `false` in `for_rent`/`sold` |
| `auc` | auction | `false` in `for_rent`/`sold` |
| `fore` | foreclosure | `false` in `for_rent`/`sold` |

**Amenity / feature flags** — use `{"value": true}` to require the feature:

| Key | Natural language |
|-----|-----------------|
| `pool` | has a pool |
| `ac` | has air conditioning |
| `wat` | waterfront (direct water access) |
| `watv` | water view (view only, no access) |
| `cityv` | city view |
| `parkv` | park view |
| `mouv` | mountain view |

**Select filters** — take a specific string value, not a range:

| Key | Natural language | Known values |
|-----|-----------------|--------------|
| `doz` | listed within N days | `"1"`, `"7"`, `"14"`, `"30"`, `"90"` |
| `55plus` | 55+ community | `"e"` = exclude, `"i"` = include only |
| `att` | keyword search | any string, e.g. `"garage"`, `"hardwood floors"` |

**Commute filters** — split across `filterState` and top-level `searchQueryState` keys:

```python
# comDest and comMax go inside filterState
filter_state = {
    "comDest": {"value": "123 Main St Tampa, FL 33602"},
    "comMax":  {"value": 30},  # max commute minutes
}

# commuteLat and commuteLng are top-level — add them after building the query state
query_state = build_search_query_state(..., filter_state=filter_state)
query_state["commuteLat"] = 27.9506
query_state["commuteLng"] = -82.4572
```

**Property type flags** — use `{"value": true/false}`:

| Key | Natural language |
|-----|-----------------|
| `isAllHomes` | all property types (default `true` for `for_sale`) |
| `sf` | single-family homes |
| `mf` | multi-family |
| `con` | condos / co-ops |
| `twnhse` | townhouses |
| `land` | lots and land |
| `manu` | manufactured homes |

**Note on expired listings**: Zillow does not expose MLS contract status. Listings whose contracts expired are removed from Zillow entirely and cannot be searched. The best proxy is `daysOnMarket: {"min": 90}` to find stale, at-risk active listings.

---

## 3. `/property` — Property Details

Get full details for a single property by its Zillow Property ID.

| Parameter | Type    | Required | Description |
|-----------|---------|----------|-------------|
| `api_key` | string  | yes      | Your Scrapeak API key |
| `zpid`    | integer | yes      | Zillow Property ID |

**Returns**: Deep property data inside `data`:
- `price`, `rentZestimate`, `zestimate`
- `bedrooms`, `bathrooms`, `livingArea`, `lotSize`
- `yearBuilt`, `homeType`, `homeStatus`
- `monthlyHoaFee`, `propertyTaxRate`
- `description`, `daysOnZillow`
- `address` object: `streetAddress`, `city`, `state`, `zipcode`

**Note**: Costs 10 credits per property. Use `/listing` first for bulk data, then call this only for properties where you need deeper detail (tax history, lot size, HOA, description, etc.).

### Confirmed Raw Fields (validated against real API responses)

Accessed via `detail.raw["data"][...]` on a `PropertyDetail`:

| Path | Type | Notes |
|------|------|-------|
| `listingSubType.isFSBO` | bool | True for FSBO listings |
| `listingSubType.isFSBA` | bool | True for agent (MLS) listings |
| `listingSubType.isPending` | bool | |
| `listingSubType.isForeclosure` | bool | |
| `listing_sub_type.is_FSBO` | bool | Snake-case duplicate of above |
| `attributionInfo.agentName` | str\|null | Agent name (MLS listings); null for FSBO |
| `attributionInfo.agentEmail` | str\|null | Agent email (MLS listings); null for FSBO |
| `attributionInfo.agentPhoneNumber` | str\|null | Agent phone (MLS listings); **null for FSBO** |
| `attributionInfo.brokerName` | str\|null | Broker name (MLS listings); null for FSBO |
| `attributionInfo.brokerPhoneNumber` | str\|null | Broker phone (MLS listings); **null for FSBO** |
| `attributionInfo.mlsId` | str | MLS ID (empty string for FSBO) |
| `attributionInfo.listingAgents` | list | Agent list (empty for FSBO) |
| `listedBy` | list | Contact info entries — see below |
| `address.streetAddress` | str | |
| `address.city` | str | |
| `address.state` | str | |
| `address.zipcode` | str | |
| `address.neighborhood` | str\|null | |
| `hdpUrl` | str | Relative path: `"/homedetails/..."` |
| `latitude` | float | |
| `longitude` | float | |
| `livingAreaValue` | int | Square footage (same as `livingArea`) |

**Phone numbers for FSBO listings** — use `listedBy`, not `attributionInfo`:

`attributionInfo.agentPhoneNumber` is always `null` for FSBO. The owner's phone is in the `listedBy` array:

```python
# Correct extraction path for FSBO owner phone
def extract_phone(raw: dict) -> str | None:
    prop_data = raw.get("data", raw)
    for entry in prop_data.get("listedBy", []):
        for element in entry.get("elements", []):
            if element.get("id") == "PHONE":
                return element.get("text")
    return None
```

`listedBy` structure:
```json
[{
  "id": "PROPERTY_OWNER",
  "elements": [
    {"id": "NAME", "text": "Property Owner", "action": {"variant": "OWNER_CONTACT", ...}},
    {"id": "PHONE", "text": "(656) 209-2222", "action": null}
  ]
}]
```

Note: Not all FSBO listings will have a phone in `listedBy` — some owners choose not to display it.

---

## 4. `/zpidByAddress` — ZPID Lookup

Find the Zillow Property ID for a street address.

| Parameter | Type    | Required | Description |
|-----------|---------|----------|-------------|
| `api_key` | string  | yes      | Your Scrapeak API key |
| `street`  | string  | yes      | Street address (e.g. "112 Forest Ave") |
| `city`    | string  | yes      | City name |
| `state`   | string  | yes      | State abbreviation |
| `zipcode` | integer | no       | ZIP code (narrows results) |

**Returns**: Array of `{ zpid, url }` matches.

```json
{
  "is_success": true,
  "data": [
    {
      "zpid": "12355600",
      "url": "https://www.zillow.com/homedetails/112-Forest-Ave-Richmond-VA-23223/12355600_zpid/"
    }
  ]
}
```

**Use case**: When you have a street address and need the zpid for `/property`.

---

## 5. `/priceChunks` — Full Market Scraping

Break a market into price ranges to overcome Zillow's 1,000-listing cap.

| Parameter | Type   | Required | Description |
|-----------|--------|----------|-------------|
| `api_key` | string | yes      | Your Scrapeak API key |
| `url`     | string | yes      | Zillow listing URL with `searchQueryState` |

**Returns**: A `task_id` — this is an async operation. The API returns optimal price ranges that you then use with `/listing` to scrape all properties in a market.

```json
{
  "is_success": true,
  "data": { "task_id": "ae5048b2-c8c7-430d-88f3-50a68b45058c" },
  "message": "Price chunking process is started."
}
```

**Use case**: Large-scale market analysis where you need every listing, not just the first page.

---

## Response Envelope

All endpoints return:

```json
{
  "is_success": true | false,
  "data": { ... },
  "message": "success" | "error description"
}
```

The client checks `is_success` and raises `ScrapeakAPIError` on failure.

---

## Rate Limits

The API returns HTTP 429 when rate-limited. The client retries up to 3 times with exponential backoff (1s, 2s, 4s).
