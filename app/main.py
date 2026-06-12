from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from app.routes.gateway import router as gateway_router
from app.routes.debug import router as debug_router
from app.middleware.logger import LoggingMiddleware
from app.middleware.auth import AuthMiddleware
from app.middleware.rate_limiter import RateLimiterMiddleware
from app.core.config import settings

def create_app():
    app = FastAPI(title=settings.APP_NAME)

    # Register Middleware
    app.add_middleware(LoggingMiddleware)
    app.add_middleware(AuthMiddleware)
    app.add_middleware(RateLimiterMiddleware)

    # Root endpoint
    @app.get("/")
    async def root():
        return {
            "message": f"Welcome to {settings.APP_NAME}",
            "status": "Running",
            "configured_routes": list(settings.ROUTES.keys()) + ["/debug/dashboard"]
        }

    # Include Routes
    app.include_router(debug_router)
    app.include_router(gateway_router)

    # Custom Error Handler
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": exc.detail, "status": "error"}
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        # Use repr() to get more detail for errors like ReadTimeout
        detail = str(exc) if str(exc) else repr(exc)
        return JSONResponse(
            status_code=500,
            content={"error": "Internal Server Error", "detail": detail, "status": "error"}
        )
    
    return app

app = create_app()
