"""Async client for the NSClock local HTTP API."""

from __future__ import annotations

import logging
from typing import Any, Literal

import aiohttp
from aiohttp.client_exceptions import ClientResponseError

from homeassistant.config_entries import ConfigEntryAuthFailed

_LOGGER = logging.getLogger(__name__)


class NightscoutClockApiError(Exception):
    """Base error for NSClock API failures."""


class NightscoutClockApiClient:
    """Client for the NSClock HTTP API.

    Owns the base URL, optional password, cookie jar, login, retry, and request
    methods. Never logs passwords, cookies, API secrets, or Wi-Fi credentials.
    """

    def __init__(
        self,
        host: str,
        password: str | None = None,
        session: aiohttp.ClientSession | None = None,
    ) -> None:
        self._host = host.rstrip("/")
        self._password = password
        self._cookie: str | None = None
        self._session = session
        self._owns_session = session is None

    @property
    def host(self) -> str:
        """Return the host (no credentials)."""
        return self._host

    def _url(self, path: str) -> str:
        return f"http://{self._host}{path}"

    def _get_session(self) -> aiohttp.ClientSession:
        """Get or create the aiohttp session."""
        if self._session is None:
            self._session = aiohttp.ClientSession(
                headers={"User-Agent": "HomeAssistant/2026.2/nsclock"}
            )
        return self._session

    async def async_close(self) -> None:
        """Close the session if this client owns it."""
        if self._owns_session and self._session is not None:
            await self._session.close()
            self._session = None

    def _attach_cookie(self, headers: dict[str, str]) -> None:
        """Attach the current auth cookie to request headers, if present."""
        if self._cookie:
            headers["Cookie"] = self._cookie

    async def _request(
        self,
        method: str,
        path: str,
        json: Any | None = None,
        data: Any | None = None,
        extra_headers: dict[str, str] | None = None,
        params: dict[str, str] | None = None,
        retry_auth: bool = True,
    ) -> Any:
        session = self._get_session()
        headers: dict[str, str] = {}
        self._attach_cookie(headers)
        if extra_headers:
            headers.update(extra_headers)

        try:
            response = await session.request(
                method,
                self._url(path),
                json=json,
                data=data,
                headers=headers,
                params=params,
            )

            # Capture auth cookie without logging its value.
            if "Set-Cookie" in response.headers:
                self._cookie = response.headers["Set-Cookie"].split(";", 1)[0]

            if response.status == 401 and retry_auth and self._password:
                # Auth expired: log in once, update cookie, retry the original request.
                _LOGGER.debug("Received 401 on %s, attempting login retry", path)
                await self.login(self._password)
                headers = {}
                self._attach_cookie(headers)
                if extra_headers:
                    headers.update(extra_headers)
                response = await session.request(
                    method,
                    self._url(path),
                    json=json,
                    data=data,
                    headers=headers,
                    params=params,
                )
                if "Set-Cookie" in response.headers:
                    self._cookie = response.headers["Set-Cookie"].split(";", 1)[0]

            response.raise_for_status()

            if response.content_type == "application/json":
                return await response.json()
            return await response.text()
        except ClientResponseError as err:
            if err.status == 401:
                raise ConfigEntryAuthFailed("Authentication failed") from err
            raise NightscoutClockApiError(
                f"Request to {path} failed: {err}"
            ) from err
        except Exception as err:
            raise NightscoutClockApiError(
                f"Request to {path} failed: {err}"
            ) from err

    async def get_status(self) -> dict[str, Any]:
        """Get device status including glucose reading."""
        return await self._request("GET", "/api/status")

    async def get_version(self) -> str:
        """Get firmware version."""
        return await self._request("GET", "/version.txt")

    async def get_revision(self) -> str:
        """Get firmware source revision."""
        return await self._request("GET", "/revision.txt")

    async def get_auth_status(self) -> dict[str, Any]:
        """Check authentication status."""
        return await self._request("GET", "/api/auth/status")

    async def login(self, password: str) -> dict[str, Any]:
        """Login with password and update session cookies."""
        return await self._request(
            "POST", "/api/auth/login", {"password": password}, retry_auth=False
        )

    async def set_display_power(self, power: Literal["on", "off"]) -> dict[str, Any]:
        """Set display power."""
        return await self._request("POST", "/api/displaypower", {"power": power})

    async def play_alarm(self, rtttl: str) -> dict[str, Any]:
        """Play alarm melody."""
        return await self._request("POST", "/api/alarm", {"rtttl": rtttl})

    async def scan_llu_patients(self) -> list[dict[str, str]]:
        """Fetch Libre Link Up patient list from the clock."""
        return await self._request("GET", "/api/llu/patients")

    async def get_logs(self) -> str:
        """Fetch the clock's log buffer (plain text)."""
        return await self._request("GET", "/api/logs")

    async def restart(self) -> dict[str, Any]:
        """Restart the clock."""
        return await self._request("POST", "/api/reset")

    async def set_face(self, face: str) -> dict[str, Any]:
        """Temporarily switch the displayed face."""
        return await self._request("POST", "/api/face", {"face": face})

    async def logout(self) -> dict[str, Any]:
        """End the current authenticated session."""
        return await self._request("POST", "/api/auth/logout")

    async def factory_reset(self) -> dict[str, Any]:
        """Restore factory settings and restart configuration."""
        return await self._request("POST", "/api/factory-reset")

    async def get_timezone_choices(self) -> list[dict[str, str]]:
        """Read the bundled timezone choices."""
        return await self._request("GET", "/tzdata.json")

    async def get_faces(self) -> list[dict[str, str]]:
        """Get active clock faces in navigation order."""
        return await self._request("GET", "/api/faces")

    async def next_face(self) -> dict[str, Any]:
        """Switch to the next active clock face."""
        return await self._request("POST", "/api/face/next")

    async def previous_face(self) -> dict[str, Any]:
        """Switch to the previous active clock face."""
        return await self._request("POST", "/api/face/prev")

    async def next_brightness(self) -> dict[str, Any]:
        """Advance one step in the temporary brightness cycle."""
        return await self._request("POST", "/api/brightness/next")

    async def previous_brightness(self) -> dict[str, Any]:
        """Go back one step in the temporary brightness cycle."""
        return await self._request("POST", "/api/brightness/prev")

    async def get_brightness(self) -> dict[str, int]:
        """Get the current temporary brightness value."""
        return await self._request("GET", "/api/brightness")

    async def set_brightness(self, value: int) -> dict[str, Any]:
        """Set a temporary brightness value."""
        return await self._request("POST", "/api/brightness", {"value": value})

    async def scan_wifi(self) -> list[dict[str, Any]] | dict[str, Any]:
        """Start or poll for a Wi-Fi scan result."""
        return await self._request("GET", "/api/wifi/scan")

    async def get_config(self) -> dict[str, Any]:
        """Get current configuration.

        Refreshes /config.json no more often than every 5-15 minutes because these are
        persisted settings, not live telemetry.
        """
        return await self._request("GET", "/config.json")

    async def save_config(self, config: dict[str, Any]) -> dict[str, Any]:
        """Save the complete device configuration."""
        return await self._request("POST", "/api/save", config)

    async def report_glucose_entries(
        self, entries: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Append glucose entries to the API glucose source."""
        return await self._request("POST", "/api/v1/entries", entries)

    async def delete_glucose_entries(self) -> dict[str, Any]:
        """Delete all API-source glucose readings."""
        return await self._request("DELETE", "/api/v1/entries")

    async def start_firmware_update(self) -> dict[str, Any]:
        """Prepare the clock for a firmware upload."""
        return await self._request("POST", "/api/update/start")

    async def get_firmware_update_status(self) -> dict[str, Any]:
        """Get the state of the firmware update."""
        return await self._request("GET", "/api/update/status")

    async def upload_firmware(self, firmware: bytes, size: int) -> dict[str, Any]:
        """Upload and install a firmware."""
        form = aiohttp.FormData()
        form.add_field(
            "firmware",
            firmware,
            filename="firmware.bin",
            content_type="application/octet-stream",
        )
        return await self._request(
            "POST",
            "/api/update",
            data=form,
            extra_headers={"X-Update-Size": str(size)},
        )

    async def get_previous_firmware(self) -> dict[str, Any]:
        """Describe the firmware in the other slot."""
        return await self._request("GET", "/api/update/previous")

    async def restore_previous_firmware(self) -> dict[str, Any]:
        """Go back to the firmware in the other slot."""
        return await self._request("POST", "/api/update/previous")

    async def carelink_signin(self) -> dict[str, Any]:
        """Start a Medtronic CareLink sign-in."""
        return await self._request("POST", "/api/carelink/signin", {})

    async def carelink_callback(self, code: str, state: str) -> str:
        """Finish a CareLink sign-in from the sign-in helper."""
        return await self._request(
            "GET",
            "/api/carelink/callback",
            params={"code": code, "state": state},
            retry_auth=False,
        )

    async def carelink_code(self, url: str) -> dict[str, Any]:
        """Finish a CareLink sign-in with the address it ended at."""
        return await self._request("POST", "/api/carelink/code", {"url": url})

    async def carelink_status(self) -> dict[str, Any]:
        """Read the clock's CareLink sign-in status."""
        return await self._request("GET", "/api/carelink/status")

    async def carelink_signout(self) -> dict[str, Any]:
        """Sign the clock out of CareLink."""
        return await self._request("POST", "/api/carelink/signout")
