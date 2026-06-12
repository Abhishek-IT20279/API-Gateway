import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from app.middleware.auth import AuthMiddleware
from app.core.config import settings

def test_auth_middleware_no_key():
    app = FastAPI()
    app.add_middleware(AuthMiddleware)
    
    @app.get("/test")
    async def test_route():
        return {"message": "success"}
        
    client = TestClient(app)
    response = client.get("/test")
    assert response.status_code == 401
    assert response.json()["error"] == "Invalid or missing API Key"

def test_auth_middleware_wrong_key():
    app = FastAPI()
    app.add_middleware(AuthMiddleware)
    
    @app.get("/test")
    async def test_route():
        return {"message": "success"}
        
    client = TestClient(app)
    response = client.get("/test", headers={"X-API-Key": "wrong-key"})
    assert response.status_code == 401

def test_auth_middleware_correct_key():
    app = FastAPI()
    app.add_middleware(AuthMiddleware)
    
    @app.get("/test")
    async def test_route():
        return {"message": "success"}
        
    client = TestClient(app)
    response = client.get("/test", headers={"X-API-Key": settings.API_KEY})
    assert response.status_code == 200
    assert response.json() == {"message": "success"}
