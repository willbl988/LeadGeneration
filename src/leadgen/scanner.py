import datetime as dt
from dataclasses import dataclass
from typing import Iterable
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


@dataclass
class LeadResult:
    business_name: str
    address: str
    website: str
    website_age_years: str
    lead_score: int
    notes: str


class LeadScanner:
    def __init__(self, api_key: str, whois_api_key: str | None = None) -> None:
        self.api_key = api_key
        self.whois_api_key = whois_api_key

    def scan(self, location: str, radius_miles: int, query: str) -> Iterable[LeadResult]:
        radius_meters = int(radius_miles * 1609.34)
        for place in self._nearby_places(location=location, radius_meters=radius_meters, query=query):
            details = self._place_details(place_id=place["place_id"])
            yield self._evaluate(details)

    def _nearby_places(self, location: str, radius_meters: int, query: str) -> Iterable[dict]:
        endpoint = "https://maps.googleapis.com/maps/api/place/textsearch/json"
        params = {
            "query": f"{query} in {location}",
            "radius": radius_meters,
            "key": self.api_key,
        }
        while True:
            response = requests.get(endpoint, params=params, timeout=30)
            response.raise_for_status()
            payload = response.json()
            for result in payload.get("results", []):
                yield result
            page_token = payload.get("next_page_token")
            if not page_token:
                break
            params = {"pagetoken": page_token, "key": self.api_key}

    def _place_details(self, place_id: str) -> dict:
        endpoint = "https://maps.googleapis.com/maps/api/place/details/json"
        params = {
            "place_id": place_id,
            "fields": "name,formatted_address,website,url",
            "key": self.api_key,
        }
        response = requests.get(endpoint, params=params, timeout=30)
        response.raise_for_status()
        payload = response.json()
        return payload.get("result", {})

    def _evaluate(self, details: dict) -> LeadResult:
        name = details.get("name", "Unknown")
        address = details.get("formatted_address", "")
        website = details.get("website", "") or ""
        notes = []

        if not website:
            score = 90
            notes.append("No website listed")
            return LeadResult(name, address, website, "", score, "; ".join(notes))

        if "facebook.com" in website:
            score = 80
            notes.append("Only Facebook page")
            return LeadResult(name, address, website, "", score, "; ".join(notes))

        website_age_years = self._get_domain_age_years(website)
        score = 50
        if website_age_years is None:
            notes.append("Website age unknown")
            website_age = ""
        else:
            website_age = f"{website_age_years:.1f}"
            if website_age_years > 5:
                score = 70
                notes.append("Website older than 5 years")
        if self._uses_facebook_only(website):
            score = max(score, 75)
            notes.append("Website points to Facebook")
        return LeadResult(name, address, website, website_age, score, "; ".join(notes))

    def _get_domain_age_years(self, website: str) -> float | None:
        if not self.whois_api_key:
            return None
        domain = urlparse(website).netloc
        if not domain:
            return None
        endpoint = "https://api.whoisxmlapi.com/v1"
        params = {
            "apiKey": self.whois_api_key,
            "domainName": domain,
            "outputFormat": "JSON",
        }
        response = requests.get(endpoint, params=params, timeout=30)
        response.raise_for_status()
        payload = response.json()
        created_raw = payload.get("WhoisRecord", {}).get("registryData", {}).get("createdDate")
        if not created_raw:
            return None
        created_at = dt.datetime.fromisoformat(created_raw.replace("Z", "+00:00"))
        age_days = (dt.datetime.now(tz=dt.timezone.utc) - created_at).days
        return age_days / 365

    def _uses_facebook_only(self, website: str) -> bool:
        try:
            response = requests.get(website, timeout=15)
            response.raise_for_status()
        except requests.RequestException:
            return False
        soup = BeautifulSoup(response.text, "html.parser")
        links = {anchor.get("href", "") for anchor in soup.find_all("a")}
        return bool(links) and all("facebook.com" in link for link in links if link)
