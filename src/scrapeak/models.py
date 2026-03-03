from __future__ import annotations

from dataclasses import dataclass, field


class ScrapeakAPIError(Exception):
    """Raised when the Scrapeak API returns an error or is_success=false."""


@dataclass
class LocationResult:
    display: str
    region_id: int
    region_type: str
    city: str
    state: str
    county: str
    lat: float
    lng: float
    raw: dict = field(default_factory=dict)

    @classmethod
    def from_api_response(cls, data: dict) -> LocationResult:
        meta = data.get("metaData", {})
        return cls(
            display=data.get("display", ""),
            region_id=meta.get("regionId", 0),
            region_type=meta.get("regionType", ""),
            city=meta.get("city", ""),
            state=meta.get("state", ""),
            county=meta.get("county", ""),
            lat=meta.get("lat", 0.0),
            lng=meta.get("lng", 0.0),
            raw=data,
        )


@dataclass
class ListingProperty:
    zpid: int
    address: str
    street_address: str
    city: str
    state: str
    zipcode: str
    price: float
    beds: int
    baths: float
    living_area: float | None
    home_type: str
    zestimate: int | None
    rent_zestimate: int | None
    days_on_zillow: int | None
    detail_url: str
    raw: dict = field(default_factory=dict)

    @classmethod
    def from_api_response(cls, data: dict) -> ListingProperty:
        home_info = data.get("hdpData", {}).get("homeInfo", {})
        return cls(
            zpid=int(data.get("zpid", 0)),
            address=data.get("address", ""),
            street_address=home_info.get("streetAddress", data.get("addressStreet", "")),
            city=home_info.get("city", data.get("addressCity", "")),
            state=home_info.get("state", data.get("addressState", "")),
            zipcode=home_info.get("zipcode", data.get("addressZipcode", "")),
            price=home_info.get("price", data.get("unformattedPrice", 0.0)),
            beds=int(home_info.get("bedrooms", data.get("beds", 0))),
            baths=float(home_info.get("bathrooms", data.get("baths", 0.0))),
            living_area=home_info.get("livingArea"),
            home_type=home_info.get("homeType", ""),
            zestimate=home_info.get("zestimate"),
            rent_zestimate=home_info.get("rentZestimate"),
            days_on_zillow=home_info.get("daysOnZillow"),
            detail_url=data.get("detailUrl", ""),
            raw=data,
        )


@dataclass
class ListingResponse:
    total_result_count: int
    total_pages: int
    properties: list[ListingProperty]
    raw: dict = field(default_factory=dict)

    @classmethod
    def from_api_response(cls, data: dict) -> ListingResponse:
        cat1 = data.get("data", data).get("cat1", {})
        search_results = cat1.get("searchResults", {})
        search_list = cat1.get("searchList", {})

        list_results = search_results.get("listResults", [])
        properties = [ListingProperty.from_api_response(item) for item in list_results]

        return cls(
            total_result_count=search_list.get("totalResultCount", len(properties)),
            total_pages=search_list.get("totalPages", 1),
            properties=properties,
            raw=data,
        )


@dataclass
class PropertyDetail:
    zpid: int
    address: str
    price: int
    rent_zestimate: int | None
    bedrooms: int
    bathrooms: float
    living_area: int | None
    home_type: str
    year_built: int | None
    lot_size: float | None
    monthly_hoa_fee: float | None
    property_tax_rate: float | None
    zestimate: int | None
    days_on_zillow: int | None
    description: str | None
    raw: dict = field(default_factory=dict)

    @classmethod
    def from_api_response(cls, data: dict) -> PropertyDetail:
        prop = data.get("data", data)
        addr = prop.get("address", {})
        full_address = (
            f"{addr.get('streetAddress', '')}, "
            f"{addr.get('city', '')} {addr.get('state', '')} "
            f"{addr.get('zipcode', '')}"
        ).strip(", ")

        return cls(
            zpid=prop.get("zpid", 0),
            address=full_address,
            price=prop.get("price", 0),
            rent_zestimate=prop.get("rentZestimate"),
            bedrooms=prop.get("bedrooms", 0),
            bathrooms=float(prop.get("bathrooms", 0)),
            living_area=prop.get("livingArea"),
            home_type=prop.get("homeType", ""),
            year_built=prop.get("yearBuilt"),
            lot_size=prop.get("lotSize"),
            monthly_hoa_fee=prop.get("monthlyHoaFee"),
            property_tax_rate=prop.get("propertyTaxRate"),
            zestimate=prop.get("zestimate"),
            days_on_zillow=prop.get("daysOnZillow"),
            description=prop.get("description"),
            raw=data,
        )


@dataclass
class ZpidResult:
    zpid: str
    url: str
    raw: dict = field(default_factory=dict)

    @classmethod
    def from_api_response(cls, data: dict) -> ZpidResult:
        return cls(
            zpid=data.get("zpid", ""),
            url=data.get("url", ""),
            raw=data,
        )
