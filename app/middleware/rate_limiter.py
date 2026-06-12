import time
from typing import Dict, Tuple
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from app.core.config import settings

class RateLimiterMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        # Store requests: {client_ip: (count, window_start)}
        self.visits: Dict[str, Tuple[int, float]] = {}

    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host
        current_time = time.time()
        
        # Clean up old window
        if client_ip in self.visits:
            count, window_start = self.visits[client_ip]
            if current_time - window_start > settings.RATE_LIMIT_WINDOW:
                # Reset window
                self.visits[client_ip] = (1, current_time)
            elif count >= settings.RATE_LIMIT_REQUESTS:
                # Rate limit exceeded
                return JSONResponse(
                    status_code=429,
                    content={
                        "error": "Rate limit exceeded", 
                        "status": "error",
                        "retry_after": int(settings.RATE_LIMIT_WINDOW - (current_time - window_start))
                    }
                )
            else:
                # Increment count
                self.visits[client_ip] = (count + 1, window_start)
        else:
            # First visit
            self.visits[client_ip] = (1, current_time)
            
        return await call_next(request)
