# Mini API Gateway

A lightweight, production-grade API Gateway built with FastAPI to explore reverse proxying, middleware chains, and security boundaries.

## Architecture

```mermaid
graph TD
    Client[Client] -->|Request| Gateway[Mini API Gateway]
    
    subgraph "Gateway Pipeline"
        Gateway --> RM[Rate Limiter Middleware]
        RM --> AM[Auth Middleware]
        AM --> LM[Logging Middleware]
        LM --> RS[Routing Service]
    end
    
    RS -->|Forward| Service1[httpbin.org]
    RS -->|Forward| Service2[Mock Backend]
```

## Features

- **Request Routing**: Dynamically routes requests based on path prefixes to target services.
- **Authentication**: Validates `X-API-Key` header for all requests except root.
- **Rate Limiting**: Fixed-window in-memory rate limiting (100 req/60s).
- **Logging**: Comprehensive request logging (method, path, status, latency).
- **Error Handling**: Graceful handling of 404 (Route Not Found), 401 (Unauthorized), 429 (Too Many Requests), and 500 (Internal Errors).

## Technical Stack

- **Framework**: FastAPI (Asynchronous, High Performance)
- **HTTP Client**: HTTPX (Used for reverse proxy forwarding)
- **Config**: Pydantic Settings
- **Testing**: Pytest with `pytest-httpx` for mocking.
- **Containerization**: Docker & Docker Compose.

## Getting Started

### Local Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the gateway:
   ```bash
   uvicorn app.main:app --reload
   ```

3. Test with Curl:
   ```bash
   # Root endpoint
   curl http://localhost:8000/
   
   # Proxy to httpbin (requires API Key)
   curl -H "X-API-Key: super-secret-key" http://localhost:8000/httpbin/get
   ```

### Docker Setup

```bash
docker-compose up --build
```

## Project Structure

```text
app/
├── core/           # Config and Security
├── middleware/     # Rate Limiter, Auth, Logger
├── routes/         # Gateway logic
└── services/       # Proxy engine
tests/              # Unit and Integration tests
docker/             # Dockerfile
```

## Learning Outcomes

- Understand the **Reverse Proxy** pattern.
- Implement **Middleware Chains** in an ASGI application.
- Explore **Request Lifecycle** from entry to backend forwarding.
- Implement **Security Boundaries** at the gateway level.
