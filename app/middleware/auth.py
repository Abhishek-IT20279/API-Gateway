from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from app.core.config import settings

class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Allow access to root and dashboard without auth
        if request.url.path in ["/", "/debug/dashboard"]:
            return await call_next(request)
            
        # Check for X-API-Key header
        api_key = request.headers.get("X-API-Key")
        
        if not api_key or api_key != settings.API_KEY:
            return JSONResponse(
                status_code=401,
                content={"error": "Invalid or missing API Key", "status": "error"}
            )
            
        return await call_next(request)
