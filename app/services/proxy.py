import httpx
from fastapi import Request, Response
from starlette.background import BackgroundTask
from typing import Tuple

class ProxyService:
    def __init__(self):
        # Increase timeout for slow backend services
        self.client = httpx.AsyncClient(timeout=30.0)

    async def forward_request(self, target_url: str, request: Request, path_override: str = None) -> Response:
        """
        Forwards the incoming FastAPI request to the target URL.
        """
        url = httpx.URL(target_url)
        path = path_override if path_override else request.url.path
        
        # Build the request to the target service
        headers = dict(request.headers)
        headers.pop("host", None)
        
        # Prepare the request
        rp_req = self.client.build_request(
            method=request.method,
            url=url.copy_with(path=path, query=request.url.query.encode("utf-8")),
            headers=headers,
            content=await request.body()
        )

        # Send the request
        rp_resp = await self.client.send(rp_req, stream=True)
        
        return Response(
            content=await rp_resp.aread(),
            status_code=rp_resp.status_code,
            headers=dict(rp_resp.headers),
            background=BackgroundTask(rp_resp.aclose)
        )

proxy_service = ProxyService()
