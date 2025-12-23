from fastapi import FastAPI, HTTPException, Depends, Request, Path, Query
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from pydantic import BaseModel, Field
from typing import Optional
import logging
from datetime import datetime, timedelta
import json

from auth import verify_token, create_token
from rate_limiter import RateLimiter
from market_analyzer import MarketAnalyzer
from search_engine import WebSearchEngine
from startup import initialize_app
from config import config
from utils import validate_sector, clean_sector_name, log_request, log_error

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize application
initialize_app()

# Initialize FastAPI app
app = FastAPI(
    title="Trade Opportunities API",
    description="Analyzes market data and provides trade opportunity insights for sectors in India",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

# Initialize components
rate_limiter = RateLimiter()
market_analyzer = MarketAnalyzer()
search_engine = WebSearchEngine()

# Models
class LoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, example="admin")
    password: str = Field(..., min_length=6, max_length=100, example="admin123")

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    username: str

class AnalysisResponse(BaseModel):
    sector: str
    report: str
    timestamp: str
    status: str = "success"

# Dependency
async def get_current_user(token: Optional[str] = None) -> str:
    """Validate authentication token - returns username or 'guest'"""
    if token is None:
        return "guest"
    return verify_token(token)

# Routes
@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - API health check"""
    return {
        "status": "operational",
        "service": "Trade Opportunities API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "login": "/auth/login",
            "analyze": "/analyze/{sector}",
            "docs": "/docs"
        }
    }

@app.post("/auth/login", tags=["Authentication"], response_model=LoginResponse)
async def login(request: LoginRequest):
    """
    Authenticate user and receive JWT token for higher rate limits
    
    **Default Test Credentials:**
    - Username: admin
    - Password: admin123
    
    **Rate Limits:**
    - Guest: 5 requests/hour
    - Authenticated: 20 requests/hour
    """
    # Simple authentication - replace with database lookup in production
    if request.username == "admin" and request.password == "admin123":
        token = create_token(request.username)
        logger.info(f"User login successful: {request.username}")
        return LoginResponse(
            access_token=token,
            token_type="bearer",
            username=request.username
        )
    
    logger.warning(f"Failed login attempt for user: {request.username}")
    raise HTTPException(status_code=401, detail="Invalid credentials")
@app.get("/analyze/{sector}", tags=["Analysis"], response_model=AnalysisResponse)
async def analyze_sector(
    sector: str = Path(
        ...,
        min_length=2,
        max_length=100,
        description="Sector name (e.g., pharmaceuticals, technology, agriculture)"
    ),
    token: Optional[str] = Query(
        None,
        description="Optional JWT token for authenticated requests"
    )
):
    """
    Analyze trade opportunities for a specific sector in India
    """
    try:
        # Input validation
        is_valid, error_msg = validate_sector(sector)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)

        sector_clean = clean_sector_name(sector)

        # Authentication and rate limiting
        user = await get_current_user(token)
        log_request(user, sector_clean)

        if not rate_limiter.is_allowed(user):
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded. Authenticated users get 20 requests/hour."
            )

        logger.info(f"Analyzing sector: {sector_clean} (User: {user})")

        # Collect market data
        search_results = await search_engine.search(sector_clean)
        if not search_results:
            raise HTTPException(
                status_code=404,
                detail=f"No market data found for sector: {sector_clean}"
            )

        # Generate analysis
        report = await market_analyzer.analyze(sector_clean, search_results)

        return AnalysisResponse(
            sector=sector,
            report=report,
            timestamp=datetime.utcnow().isoformat(),
            status="success"
        )

    except HTTPException:
        raise
    except Exception as e:
        log_error("sector analysis", str(e))
        raise HTTPException(
            status_code=500,
            detail="Internal server error during analysis"
        )

@app.get("/health", tags=["Health"])
async def health_check():
    """Get API health status and service availability"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "gemini_api": "configured" if config.GEMINI_API_KEY else "not_configured",
            "search_engine": "operational",
            "rate_limiting": "active",
            "authentication": "operational"
        },
        "rate_limits": {
            "guest": f"{config.RATE_LIMIT_GUEST[0]} requests per {config.RATE_LIMIT_GUEST[1]} minutes",
            "authenticated": f"{config.RATE_LIMIT_AUTH[0]} requests per {config.RATE_LIMIT_AUTH[1]} minutes"
        }
    }

# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with consistent response format"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status": "error",
            "timestamp": datetime.utcnow().isoformat()
        },
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions"""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "status": "error",
            "timestamp": datetime.utcnow().isoformat()
        },
    )

# Custom OpenAPI documentation
def custom_openapi():
    """Customize OpenAPI documentation"""
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="Trade Opportunities API",
        version="1.0.0",
        description="Analyzes market data and provides trade opportunity insights for specific sectors in India",
        routes=app.routes,
    )
    
    openapi_schema["info"]["x-logo"] = {
        "url": "https://fastapi.tiangolo.com/img/logo-margin/logo-teal.png"
    }
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=config.HOST,
        port=config.PORT,
        log_level="info" if not config.DEBUG else "debug"
    )
