"""Build Zillow search URLs with searchQueryState from location data."""

from __future__ import annotations

import json
from typing import Literal
from urllib.parse import quote

from scrapeak.models import LocationResult

# Zillow uses numeric codes for region types in searchQueryState.
REGION_TYPE_MAP: dict[str, int] = {
    "city": 6,
    "county": 4,
    "neighborhood": 7,
    "state": 2,
    "zipcode": 3,
}

ListingStatus = Literal["for_sale", "for_rent", "sold"]

# Base filterState for each listing status.
# The user's filter_state kwarg is merged on top of these.
#
# Zillow filterState short codes (for reference when adding filter_state overrides):
#   Listing status flags ({"value": true/false}):
#     fr   = for rent              fsba = for sale by agent
#     fsbo = for sale by owner     nc   = new construction
#     cmsn = coming soon           auc  = auction
#     fore = foreclosure           rs   = recently sold
#   Range filters ({"min": N, "max": N}):
#     price = purchase price (USD)         mp    = monthly payment/rent (USD)
#     beds  = bedrooms                     baths = bathrooms
#     sqft  = living area (sq ft)          lot   = lot size (sq ft)
#     built = year built                   daysOnMarket = days listed
#   Amenity/feature flags ({"value": true}):
#     pool  = has pool             ac    = air conditioning
#     wat   = waterfront           cityv = city view
#     mouv  = mountain view        parkv = park view
#     watv  = water view (no water access, just view)
#   Select filters ({"value": "<string>"}):
#     doz   = days on Zillow — "1", "7", "14", "30", "90" (listed within N days)
#     55plus = 55+ community — "e" = exclude, "i" = include only
#     att   = keyword search — any string (e.g. "garage", "hardwood floors")
#   Commute filters (top-level searchQueryState keys, NOT inside filterState):
#     filterState: comDest = {"value": "<address string>"}  comMax = {"value": <minutes int>}
#     top-level:   commuteLat = <float>  commuteLng = <float>  (destination coordinates)
#   Property type flags ({"value": true/false}):
#     isAllHomes = all types (default for for_sale)
#     sf   = single-family        mf   = multi-family
#     con  = condo/co-op          twnhse = townhouse
#     land = lots/land            manu = manufactured
#   Sort (sortSelection: {"value": "..."}):
#     globalrelevanceex = default relevance    days = newest first
#     priced = price high→low                 pricea = price low→high
STATUS_FILTER_STATE: dict[str, dict] = {
    "for_sale": {
        "sortSelection": {"value": "globalrelevanceex"},
        "isAllHomes": {"value": True},  # include all property types
    },
    "for_rent": {
        "sortSelection": {"value": "globalrelevanceex"},
        "fr": {"value": True},     # for rent = on
        "fsba": {"value": False},  # for sale by agent = off
        "fsbo": {"value": False},  # for sale by owner = off
        "nc": {"value": False},    # new construction = off
        "cmsn": {"value": False},  # coming soon = off
        "auc": {"value": False},   # auction = off
        "fore": {"value": False},  # foreclosure = off
    },
    "sold": {
        "sortSelection": {"value": "globalrelevanceex"},
        "rs": {"value": True},     # recently sold = on
        "fsba": {"value": False},  # for sale by agent = off
        "fsbo": {"value": False},  # for sale by owner = off
        "nc": {"value": False},    # new construction = off
        "cmsn": {"value": False},  # coming soon = off
        "auc": {"value": False},   # auction = off
        "fore": {"value": False},  # foreclosure = off
    },
}

# URL path segment appended after the location slug for each status.
# for_sale: /tampa-fl/?...
# for_rent: /tampa-fl/rentals/?...
# sold:     /tampa-fl/sold/?...
STATUS_URL_PATH: dict[str, str] = {
    "for_sale": "",
    "for_rent": "rentals/",
    "sold": "sold/",
}


def build_city_slug(city: str, state: str) -> str:
    """Convert city and state to a Zillow URL slug.

    Example: ("Tampa", "FL") -> "tampa-fl"
    """
    city_part = city.lower().replace(" ", "-")
    state_part = state.lower()
    return f"{city_part}-{state_part}"


def build_map_bounds(lat: float, lng: float, offset: float = 0.3) -> dict:
    """Build a bounding box around a lat/lng point.

    The offset determines how large the bounding box is in degrees.
    Default 0.3 degrees (~20 miles) works for most cities.
    """
    return {
        "north": lat + offset,
        "south": lat - offset,
        "east": lng + offset,
        "west": lng - offset,
    }


def build_search_query_state(
    region_id: int,
    region_type_numeric: int,
    lat: float,
    lng: float,
    page: int = 1,
    listing_status: ListingStatus = "for_sale",
    filter_state: dict | None = None,
) -> dict:
    """Build the searchQueryState JSON structure that Zillow expects.

    Zillow requires mapBounds to be present for the listing API to return results.

    listing_status controls the base filterState preset:
        "for_sale" (default) — active for-sale listings
        "for_rent"           — rental listings (/rentals/ path)
        "sold"               — recently sold listings (/sold/ path)

    Use filter_state to override or extend the status preset. Keys are merged,
    so you only need to specify the filters you want to change. See api-reference.md
    for the full list of supported filterState keys.

    Example — rentals with a minimum rent of $1,300:
        listing_status="for_rent", filter_state={"mp": {"min": 1300}}

    Example — for-sale, price range + single-family only:
        filter_state={"price": {"min": 100000, "max": 400000}, "isMultiFamily": {"value": False}}
    """
    base_filter_state = dict(STATUS_FILTER_STATE[listing_status])
    if filter_state:
        base_filter_state.update(filter_state)

    state: dict = {
        "isMapVisible": True,
        "mapBounds": build_map_bounds(lat, lng),
        "filterState": base_filter_state,
        "isListVisible": True,
        "regionSelection": [
            {
                "regionId": region_id,
                "regionType": region_type_numeric,
            }
        ],
    }

    if page > 1:
        state["pagination"] = {"currentPage": page}
    else:
        state["pagination"] = {}

    return state


def build_search_url(
    location: LocationResult,
    page: int = 1,
    listing_status: ListingStatus = "for_sale",
    filter_state: dict | None = None,
) -> str:
    """Build a full Zillow search URL from a LocationResult.

    The URL includes the searchQueryState parameter that the Scrapeak
    /listing endpoint requires.

    listing_status controls both the URL path and the base filterState:
        "for_sale" (default) -> /city-st/?searchQueryState=...
        "for_rent"           -> /city-st/rentals/?searchQueryState=...
        "sold"               -> /city-st/sold/?searchQueryState=...

    Pass filter_state to apply additional filters on top of the status preset.
    See build_search_query_state() and api-reference.md for supported keys.
    """
    region_type_str = location.region_type.lower()
    region_type_numeric = REGION_TYPE_MAP.get(region_type_str)
    if region_type_numeric is None:
        raise ValueError(
            f"Unknown region type '{region_type_str}'. Known types: {list(REGION_TYPE_MAP.keys())}"
        )

    slug = build_city_slug(location.city, location.state)
    query_state = build_search_query_state(
        region_id=location.region_id,
        region_type_numeric=region_type_numeric,
        lat=location.lat,
        lng=location.lng,
        page=page,
        listing_status=listing_status,
        filter_state=filter_state,
    )

    url_path = STATUS_URL_PATH[listing_status]
    query_state_json = json.dumps(query_state, separators=(",", ":"))
    return f"https://www.zillow.com/{slug}/{url_path}?searchQueryState={quote(query_state_json)}"
