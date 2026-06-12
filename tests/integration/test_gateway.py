import pytest
import httpx
from fastapi.testclient import TestClient
from pytest_httpx import HTTPXMock
from app.main import create_app
from app.core.config import settings
from unittest.mock import AsyncMock, patch

@pytest.fixture
def client():
    # Create a fresh app
    app = create_app()
    
    # Simple trick to inject a mock limiter for integration tests
    # We find the middleware and replace its limiter
    mock_limiter = AsyncMock()
    mock_limiter.is_allowed.return_value = (True, 0)
    
    # We'll use a context manager or direct assignment if possible
    # Since we are using create_app(), we can't easily reach into the middleware before it starts
    # But we can patch the get_rate_limiter function
    with patch("app.middleware.rate_limiter.get_rate_limiter", return_value=mock_limiter):
        yield TestClient(app), mock_limiter

def test_gateway_routing(client, httpx_mock: HTTPXMock):
    test_client, mock_limiter = client
    # Mock the target service
    httpx_mock.add_response(
        method="GET",
        url="http://127.0.0.1/get",
        json={"mocked": "response"},
        status_code=200
    )
    
    # Hit the gateway
    response = test_client.get(
        "/httpbin/get",
        headers={"X-API-Key": settings.API_KEY}
    )
    
    assert response.status_code == 200
    assert response.json() == {"mocked": "response"}
    assert mock_limiter.is_allowed.called

def test_rate_limiting_integration(client):
    test_client, mock_limiter = client
    
    # Simulate rate limit hit
    mock_limiter.is_allowed.return_value = (False, 30)
    
    response = test_client.get("/", headers={"X-API-Key": settings.API_KEY})
    assert response.status_code == 429
    assert response.json()["error"] == "Rate limit exceeded"
    assert response.json()["retry_after"] == 30
