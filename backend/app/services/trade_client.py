from urllib.parse import quote

import requests

from app.core.config import settings


class TradeAPIError(RuntimeError):
    """The PoE trade site could not be reached or returned an error."""

    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.status_code = status_code


class TradeRateLimitError(TradeAPIError):
    """The trade site asked us to slow down."""

    def __init__(self, retry_after: int):
        super().__init__(f"Rate limited by the PoE trade API. Retry after {retry_after} seconds.", 429)
        self.retry_after = retry_after


class TradeClient:
    """Thin HTTP client for the official Path of Exile 2 trade API."""

    BASE_URL = "https://www.pathofexile.com/api/trade2"
    FETCH_BATCH_SIZE = 10  # the API refuses more than 10 ids per fetch

    def __init__(self):
        self._session: requests.Session | None = None

    @property
    def session(self) -> requests.Session:
        if self._session is None:
            session = requests.Session()
            session.headers.update(
                {
                    "User-Agent": settings.POE_USER_AGENT,
                    "Accept": "application/json",
                }
            )
            if settings.POESESSID:
                session.cookies.set("POESESSID", settings.POESESSID, domain="www.pathofexile.com")
            self._session = session
        return self._session

    def reset_session(self) -> None:
        """Drop the HTTP session so the next request uses the current User-Agent and POESESSID."""
        if self._session is not None:
            self._session.close()
        self._session = None

    def search(self, league: str, payload: dict) -> dict:
        endpoint = f"search/{settings.POE_REALM}/{quote(league, safe='')}"
        return self._request("POST", endpoint, json=payload)

    def fetch(self, item_ids: list[str], query_id: str) -> dict:
        if len(item_ids) > self.FETCH_BATCH_SIZE:
            raise ValueError(f"fetch accepts at most {self.FETCH_BATCH_SIZE} ids per call")
        endpoint = f"fetch/{','.join(item_ids)}"
        return self._request("GET", endpoint, params={"query": query_id, "realm": settings.POE_REALM})

    def get(self, endpoint: str) -> dict:
        return self._request("GET", endpoint)

    def _request(self, method: str, endpoint: str, **kwargs) -> dict:
        url = f"{self.BASE_URL}/{endpoint}"
        try:
            response = self.session.request(method, url, timeout=20, **kwargs)
        except requests.RequestException as error:
            raise TradeAPIError(f"Could not reach the PoE trade API: {error}") from error
        return self._handle_response(response)

    def _handle_response(self, response: requests.Response) -> dict:
        if response.status_code == 429:
            try:
                retry_after = int(response.headers.get("Retry-After", 60))
            except ValueError:
                retry_after = 60
            raise TradeRateLimitError(retry_after)

        if response.status_code >= 400:
            detail = ""
            try:
                detail = response.json().get("error", {}).get("message", "")
            except ValueError:
                pass
            raise TradeAPIError(
                f"PoE trade API returned HTTP {response.status_code}" + (f": {detail}" if detail else ""),
                502,
            )

        try:
            return response.json()
        except ValueError as error:
            raise TradeAPIError("PoE trade API returned a response that is not JSON.") from error


trade_client = TradeClient()
