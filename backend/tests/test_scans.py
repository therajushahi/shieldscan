import pytest
from httpx import AsyncClient


async def _get_auth_headers(client: AsyncClient) -> dict:
    """Helper: register, login, return auth headers."""
    await client.post(
        "/api/v1/auth/register",
        json={"email": "scanner@example.com", "password": "TestPass123"},
    )
    login_resp = await client.post(
        "/api/v1/auth/login/json",
        json={"email": "scanner@example.com", "password": "TestPass123"},
    )
    token = login_resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_create_scan(client: AsyncClient):
    headers = await _get_auth_headers(client)
    response = await client.post(
        "/api/v1/scans",
        json={"target_url": "https://example.com"},
        headers=headers,
    )
    assert response.status_code == 202
    data = response.json()
    assert data["target_url"] == "https://example.com"
    assert data["status"] == "pending"
    assert data["checks_total"] == 12


@pytest.mark.asyncio
async def test_create_scan_ssrf_blocked(client: AsyncClient):
    headers = await _get_auth_headers(client)
    response = await client.post(
        "/api/v1/scans",
        json={"target_url": "http://localhost:8080"},
        headers=headers,
    )
    assert response.status_code == 422  # Validation error from Pydantic


@pytest.mark.asyncio
async def test_create_scan_private_ip_blocked(client: AsyncClient):
    headers = await _get_auth_headers(client)
    response = await client.post(
        "/api/v1/scans",
        json={"target_url": "http://192.168.1.1"},
        headers=headers,
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_scans(client: AsyncClient):
    headers = await _get_auth_headers(client)
    await client.post(
        "/api/v1/scans",
        json={"target_url": "https://example.com"},
        headers=headers,
    )
    response = await client.get("/api/v1/scans", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1


@pytest.mark.asyncio
async def test_get_scan(client: AsyncClient):
    headers = await _get_auth_headers(client)
    create_resp = await client.post(
        "/api/v1/scans",
        json={"target_url": "https://example.com"},
        headers=headers,
    )
    scan_id = create_resp.json()["id"]

    response = await client.get(f"/api/v1/scans/{scan_id}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == scan_id
    assert "findings" in data


@pytest.mark.asyncio
async def test_delete_scan(client: AsyncClient):
    headers = await _get_auth_headers(client)
    create_resp = await client.post(
        "/api/v1/scans",
        json={"target_url": "https://example.com"},
        headers=headers,
    )
    scan_id = create_resp.json()["id"]

    response = await client.delete(f"/api/v1/scans/{scan_id}", headers=headers)
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_scan_not_found(client: AsyncClient):
    headers = await _get_auth_headers(client)
    response = await client.get(
        "/api/v1/scans/00000000-0000-0000-0000-000000000000",
        headers=headers,
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_unauthenticated_scan(client: AsyncClient):
    response = await client.post(
        "/api/v1/scans",
        json={"target_url": "https://example.com"},
    )
    assert response.status_code == 401
