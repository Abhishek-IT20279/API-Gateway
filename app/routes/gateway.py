from fastapi import APIRouter, Request, HTTPException
from app.services.proxy import proxy_service
from app.core.config import settings

router = APIRouter()

@router.api_route("/{path_prefix}/{rest_of_path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def gateway_route(path_prefix: str, rest_of_path: str, request: Request):
    """
    Dynamic route that matches the path prefix to a target service.
    """
    # Create the full path to check against settings.ROUTES
    full_prefix = f"/{path_prefix}"
    
    if full_prefix not in settings.ROUTES:
        raise HTTPException(status_code=404, detail=f"No route configured for {full_prefix}")
    
    target_base_url = settings.ROUTES[full_prefix]
    
    # Strip the prefix from the path for the target service
    # e.g. /httpbin/get -> /get
    path = request.url.path
    if path.startswith(full_prefix):
        path = path[len(full_prefix):]
    if not path.startswith("/"):
        path = "/" + path
        
    # Forward the request with the modified path
    return await proxy_service.forward_request(target_base_url, request, path_override=path)
