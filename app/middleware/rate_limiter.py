import time
from typing import Dict, Tuple
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from app.core.config import settings

from app.services.rate_limiter_service import get_rate_limiter
from app.core.config import settings

class RateLimiterMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.limiter = get_rate_limiter()

    async def dispatch(self, request: Request, call_next):
        # We can limit by IP or by API Key if available
        # For this demo, let's stick to IP
        client_id = request.client.host
        
        allowed, retry_after = await self.limiter.is_allowed(client_id)
        
        if not allowed:
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Rate limit exceeded", 
                    "status": "error",
                    "retry_after": retry_after,
                    "algorithm": settings.RATE_LIMIT_ALGORITHM
                }
            )
            
        return await call_next(request)
