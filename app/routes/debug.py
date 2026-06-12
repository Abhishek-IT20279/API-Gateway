from fastapi import APIRouter, Request, Response
from fastapi.responses import HTMLResponse
from app.core.config import settings

router = APIRouter(prefix="/debug")

@router.get("/test-rate-limit")
async def test_rate_limit(request: Request):
    """
    Simple endpoint to test the rate limiter.
    Returns the current configuration.
    """
    return {
        "status": "success",
        "message": "If you see this, you are within the rate limit.",
        "config": {
            "algorithm": settings.RATE_LIMIT_ALGORITHM,
            "requests": settings.RATE_LIMIT_REQUESTS,
            "window": settings.RATE_LIMIT_WINDOW
        },
        "client_ip": request.client.host
    }

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    """
    Simple HTML dashboard to trigger requests and see results.
    """
    return """
    <html>
        <head>
            <title>API Gateway Debug</title>
            <style>
                body { font-family: sans-serif; padding: 20px; background: #f0f2f5; }
                .card { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); max-width: 600px; margin: auto; }
                button { background: #007bff; color: white; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer; }
                button:hover { background: #0056b3; }
                #results { margin-top: 20px; padding: 10px; background: #eee; border-radius: 4px; min-height: 50px; white-space: pre-wrap; }
            </style>
        </head>
        <body>
            <div class="card">
                <h1>Gateway Debug Dashboard</h1>
                <p>Current Algorithm: <strong>""" + settings.RATE_LIMIT_ALGORITHM + """</strong></p>
                <button onclick="hitApi()">Hit Test Endpoint</button>
                <div id="results">Response will appear here...</div>
            </div>
            <script>
                async function hitApi() {
                    const res = await fetch('/debug/test-rate-limit', {
                        headers: {'X-API-Key': '""" + settings.API_KEY + """'}
                    });
                    const data = await res.json();
                    document.getElementById('results').innerText = 
                        `Status: ${res.status}\nBody: ${JSON.stringify(data, null, 2)}`;
                }
            </script>
        </body>
    </html>
    """
