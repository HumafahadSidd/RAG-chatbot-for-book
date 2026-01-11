import logging

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from .api.chat import router as chat_router
from .api.mode import router as mode_router
from .api.session import router as session_router
from .config.settings import settings
from .middleware.rate_limiter import check_rate_limit
from .utils.logging_config import get_logger

logger = get_logger(__name__)

class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip rate limiting for health checks and static files
        if request.url.path in ["/", "/health"]:
            return await call_next(request)

        # Get client IP address
        client_ip = request.client.host

        # Check rate limit
        try:
            check_rate_limit(client_ip)
        except HTTPException:
            logger.warning(f"Rate limit exceeded for IP: {client_ip}")
            return Response(
                status_code=429,
                content="Rate limit exceeded. Please try again later."
            )

        response = await call_next(request)
        return response


# Create FastAPI app instance
app = FastAPI(
    title="RAG Chatbot API",
    description="API for RAG Chatbot with dual-mode operation",
    version="1.0.0"
)

# Add custom rate limiting middleware
app.add_middleware(RateLimitMiddleware)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(chat_router, prefix="/api", tags=["chat"])
app.include_router(mode_router, prefix="/api", tags=["mode"])
app.include_router(session_router, prefix="/api", tags=["session"])

@app.get("/")
async def root():
    logger.info("Root endpoint accessed")
    return {"message": "RAG Chatbot API is running"}

@app.get("/health")
async def health_check():
    logger.info("Health check endpoint accessed")
    return {"status": "healthy"}