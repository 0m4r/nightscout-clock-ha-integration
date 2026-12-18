"""Tests for the NSClock HTTP API client."""

from unittest.mock import AsyncMock, patch

from custom_components.nsclock.api import NightscoutClockApiClient


async def test_report_glucose_entries_uses_api_source_endpoint() -> None:
    client = NightscoutClockApiClient("nsclock.local")
    entries = [
        {
            "dateString": "2026-10-19T14:39:00.000Z",
            "sgv": 118,
            "date": 1_792_420_740_000,
        }
    ]

    with patch.object(
        client,
        "_request",
        new_callable=AsyncMock,
        return_value={"status": "ok"},
    ) as request:
        await client.report_glucose_entries(entries)

    request.assert_awaited_once_with("POST", "/api/v1/entries", entries)


async def test_set_face_uses_face_endpoint() -> None:
    client = NightscoutClockApiClient("nsclock.local")

    with patch.object(
        client,
        "_request",
        new_callable=AsyncMock,
        return_value={"status": "ok", "face": "big_text"},
    ) as request:
        await client.set_face("big_text")

    request.assert_awaited_once_with("POST", "/api/face", {"face": "big_text"})


async def test_login_disables_auth_retry() -> None:
    client = NightscoutClockApiClient("nsclock.local", "password")
    with patch.object(
        client, "_request", new_callable=AsyncMock, return_value={"status": "invalid"}
    ) as request:
        await client.login("password")

    request.assert_awaited_once_with(
        "POST", "/api/auth/login", {"password": "password"}, retry_auth=False
    )


async def test_new_firmware_and_display_endpoints() -> None:
    client = NightscoutClockApiClient("nsclock.local")
    with patch.object(
        client, "_request", new_callable=AsyncMock, return_value="revision"
    ) as request:
        assert await client.get_revision() == "revision"
    request.assert_awaited_once_with("GET", "/revision.txt")

    calls = [
        (client.restart, "POST", "/api/reset", None),
        (client.get_faces, "GET", "/api/faces", None),
        (client.next_face, "POST", "/api/face/next", None),
        (client.previous_face, "POST", "/api/face/prev", None),
        (client.next_brightness, "POST", "/api/brightness/next", None),
        (client.previous_brightness, "POST", "/api/brightness/prev", None),
        (client.get_brightness, "GET", "/api/brightness", None),
        (client.scan_wifi, "GET", "/api/wifi/scan", None),
    ]
    for method, http_method, path, body in calls:
        with patch.object(client, "_request", new_callable=AsyncMock) as request:
            await method()
        if body is not None:
            request.assert_awaited_once_with(http_method, path, body)
        else:
            request.assert_awaited_once_with(http_method, path)

    with patch.object(client, "_request", new_callable=AsyncMock) as request:
        await client.set_brightness(101)
    request.assert_awaited_once_with("POST", "/api/brightness", {"value": 101})


async def test_delete_glucose_entries_uses_api_source_endpoint() -> None:
    client = NightscoutClockApiClient("nsclock.local")
    with patch.object(
        client, "_request", new_callable=AsyncMock, return_value={"status": "ok"}
    ) as request:
        await client.delete_glucose_entries()
    request.assert_awaited_once_with("DELETE", "/api/v1/entries")


async def test_firmware_update_endpoints() -> None:
    client = NightscoutClockApiClient("nsclock.local")
    calls = [
        (client.start_firmware_update, "POST", "/api/update/start", None, None),
        (client.get_firmware_update_status, "GET", "/api/update/status", None, None),
        (client.get_previous_firmware, "GET", "/api/update/previous", None, None),
        (client.restore_previous_firmware, "POST", "/api/update/previous", None, None),
    ]
    for method, http_method, path, body, extra in calls:
        with patch.object(client, "_request", new_callable=AsyncMock) as request:
            await method()
        if body is not None:
            request.assert_awaited_once_with(http_method, path, body)
        else:
            request.assert_awaited_once_with(http_method, path)


async def test_upload_firmware_sends_multipart_with_size_header() -> None:
    client = NightscoutClockApiClient("nsclock.local")
    firmware = b"fake-firmware-bytes"
    with patch.object(
        client, "_request", new_callable=AsyncMock, return_value={"status": "ok"}
    ) as request:
        await client.upload_firmware(firmware, len(firmware))
    args, kwargs = request.call_args
    assert args == ("POST", "/api/update")
    assert kwargs.get("json") is None
    assert kwargs["data"] is not None
    assert kwargs["extra_headers"] == {"X-Update-Size": str(len(firmware))}


async def test_carelink_signin_uses_signin_endpoint() -> None:
    client = NightscoutClockApiClient("nsclock.local")
    with patch.object(
        client, "_request", new_callable=AsyncMock, return_value={"url": "https://example.com/signin"}
    ) as request:
        await client.carelink_signin()
    request.assert_awaited_once_with("POST", "/api/carelink/signin", {})


async def test_carelink_callback_uses_query_params_and_no_auth_retry() -> None:
    client = NightscoutClockApiClient("nsclock.local")
    with patch.object(
        client, "_request", new_callable=AsyncMock, return_value="<html>ok</html>"
    ) as request:
        await client.carelink_callback("abc123", "xyz789")
    args, kwargs = request.call_args
    assert args == ("GET", "/api/carelink/callback")
    assert kwargs.get("json") is None
    assert kwargs.get("data") is None
    assert kwargs.get("extra_headers") is None
    assert kwargs["params"] == {"code": "abc123", "state": "xyz789"}
    assert kwargs["retry_auth"] is False


async def test_carelink_code_uses_code_endpoint() -> None:
    client = NightscoutClockApiClient("nsclock.local")
    with patch.object(
        client, "_request", new_callable=AsyncMock, return_value={"status": "ok"}
    ) as request:
        await client.carelink_code("com.medtronic.carepartner:/sso?code=abc&state=xyz")
    request.assert_awaited_once_with(
        "POST", "/api/carelink/code", {"url": "com.medtronic.carepartner:/sso?code=abc&state=xyz"}
    )


async def test_carelink_status_uses_status_endpoint() -> None:
    client = NightscoutClockApiClient("nsclock.local")
    with patch.object(
        client, "_request", new_callable=AsyncMock, return_value={"signedIn": True}
    ) as request:
        await client.carelink_status()
    request.assert_awaited_once_with("GET", "/api/carelink/status")


async def test_carelink_signout_uses_signout_endpoint() -> None:
    client = NightscoutClockApiClient("nsclock.local")
    with patch.object(
        client, "_request", new_callable=AsyncMock, return_value={"status": "ok"}
    ) as request:
        await client.carelink_signout()
    request.assert_awaited_once_with("POST", "/api/carelink/signout")
