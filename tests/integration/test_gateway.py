import pytest
import httpx
from fastapi.testclient import TestClient
from pytest_httpx import HTTPXMock
from app.main import create_app
from app.core.config import settings

@pytest.fixture
def client():
    # Create a fresh app for each test to reset middleware state (like rate limiting)
    app = create_app()
    return TestClient(app)

def test_gateway_routing(client, httpx_mock: HTTPXMock):
    # Mock the target service
    httpx_mock.add_response(
        method="GET",
        url="https://httpbin.org/get",
        json={"mocked": "response"},
        status_code=200
    )
    
    # Hit the gateway
    response = client.get(
        "/httpbin/get",
        headers={"X-API-Key": settings.API_KEY}
    )
    
    assert response.status_code == 200
    assert response.json() == {"mocked": "response"}

def test_gateway_invalid_route(client):
    response = client.get(
        "/invalid/path",
        headers={"X-API-Key": settings.API_KEY}
    )
    assert response.status_code == 404
    assert "No route configured" in response.json()["error"]

def test_rate_limiting(client):
    # This might be tricky because of in-memory state, 
    # but we can try to hit it multiple times if we lower the limit for testing
    settings.RATE_LIMIT_REQUESTS = 2
    settings.RATE_LIMIT_WINDOW = 10
    
    # Request 1
    resp1 = client.get("/", headers={"X-API-Key": settings.API_KEY})
    assert resp1.status_code == 200
    
    # Request 2
    resp2 = client.get("/", headers={"X-API-Key": settings.API_KEY})
    assert resp2.status_code == 200
    
    # Request 3 - Should be rate limited
    resp3 = client.get("/", headers={"X-API-Key": settings.API_KEY})
    assert resp3.status_code == 429
    assert resp3.json()["error"] == "Rate limit exceeded"
