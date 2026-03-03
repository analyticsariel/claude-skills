"""HTTP client for the Scrapeak Zillow API."""

from __future__ import annotations

import time

import requests

from scrapeak.models import (
    ListingResponse,
    LocationResult,
    PropertyDetail,
    ScrapeakAPIError,
    ZpidResult,
)

BASE_URL = "https://app.scrapeak.com/v1/scrapers/zillow"
MAX_RETRIES = 3
TIMEOUT_SECONDS = 30


class ScrapeakClient:
    """Client for the Scrapeak Zillow scraping API.

    Wraps all 5 API endpoints with typed returns, automatic retries
    on rate limits, and is_success validation.
    """

    def __init__(self, api_key: str):
        self._api_key = api_key
        self._session = requests.Session()

    def get_location(self, query: str) -> list[LocationResult]:
        """Search for a location by name.

        Uses the /locationSuggestions endpoint.
        Returns a list of matching locations (cities, neighborhoods, etc.).
        """
        data = self._request("locationSuggestions", {"q": query})
        results = data.get("data", {}).get("results", [])
        return [LocationResult.from_api_response(item) for item in results]

    def get_listings(self, zillow_url: str) -> ListingResponse:
        """Get property listings from a Zillow search URL.

        Uses the /listing endpoint.
        The URL must include a searchQueryState parameter.
        """
        data = self._request("listing", {"url": zillow_url})
        return ListingResponse.from_api_response(data)

    def get_property(self, zpid: int) -> PropertyDetail:
        """Get detailed information for a specific property.

        Uses the /property endpoint.
        """
        data = self._request("property", {"zpid": zpid})
        return PropertyDetail.from_api_response(data)

    def get_zpid_by_address(
        self,
        street: str,
        city: str,
        state: str,
        zipcode: str | None = None,
    ) -> list[ZpidResult]:
        """Look up Zillow Property IDs by address.

        Uses the /zpidByAddress endpoint.
        """
        params: dict = {"street": street, "city": city, "state": state}
        if zipcode is not None:
            params["zipcode"] = zipcode

        data = self._request("zpidByAddress", params)
        results = data.get("data", [])
        return [ZpidResult.from_api_response(item) for item in results]

    def _request(self, endpoint: str, params: dict) -> dict:
        """Make an authenticated request to the Scrapeak API.

        Handles: API key injection, HTTP errors, is_success checking,
        and retry with exponential backoff on rate limits (429).
        """
        params["api_key"] = self._api_key
        url = f"{BASE_URL}/{endpoint}"

        for attempt in range(MAX_RETRIES):
            response = self._session.get(url, params=params, timeout=TIMEOUT_SECONDS)

            if response.status_code == 429:
                wait = 2**attempt
                time.sleep(wait)
                continue

            response.raise_for_status()
            data = response.json()

            if not data.get("is_success", True):
                raise ScrapeakAPIError(
                    f"API error on /{endpoint}: {data.get('message', 'unknown error')}"
                )

            return data

        raise ScrapeakAPIError(f"Max retries exceeded for /{endpoint} due to rate limiting")
