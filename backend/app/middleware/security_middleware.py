import time
from collections import defaultdict
from fastapi import Request, Response, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        return response

class CSRFProtectionMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp, safe_methods: list = ["GET", "HEAD", "OPTIONS"]):
        super().__init__(app)
        self.safe_methods = safe_methods

    async def dispatch(self, request: Request, call_next):
        if request.method not in self.safe_methods:
            # Check for a CSRF token in the headers for state-changing requests
            # This is a basic implementation. In a real app, you would validate this token 
            # against a token stored in the user's session/cookie.
            csrf_token = request.headers.get("X-CSRF-Token")
            if not csrf_token:
                # We return 403 Forbidden for missing CSRF
                return Response("CSRF token missing", status_code=403)
        
        response = await call_next(request)
        return response

class SimpleRateLimitMiddleware(BaseHTTPMiddleware):
    """
    A simple in-memory rate limiter for demonstration purposes.
    In production, use Redis or a distributed store to handle multiple workers.
    """
    def __init__(self, app: ASGIApp):
        super().__init__(app)
        self.request_counts = defaultdict(list)
        
        # Requests per minute
        self.DEFAULT_LIMIT = 60
        self.STRICT_LIMIT = 10
        self.STRICT_PATHS = ["/api/v1/extract-pdf", "/api/v1/analyze"]

    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "unknown"
        path = request.url.path
        
        limit = self.STRICT_LIMIT if any(path.startswith(p) for p in self.STRICT_PATHS) else self.DEFAULT_LIMIT
        
        now = time.time()
        # Clean up old requests (older than 60 seconds)
        self.request_counts[client_ip] = [t for t in self.request_counts[client_ip] if now - t < 60]
        
        if len(self.request_counts[client_ip]) >= limit:
            return Response(
                "Too Many Requests. Please try again later.", 
                status_code=429,
                headers={"Retry-After": "60"}
            )
            
        self.request_counts[client_ip].append(now)
        
        response = await call_next(request)
        return response
