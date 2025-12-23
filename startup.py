"""Application startup configuration and initialization"""

import logging
import sys
from config import config

logger = logging.getLogger(__name__)

def check_gemini_api():
    """Check if Gemini API is properly configured"""
    if not config.GEMINI_API_KEY:
        logger.warning("⚠️  GEMINI_API_KEY not configured. Set environment variable for full functionality.")
        return False
    logger.info("✓ Gemini API configured")
    return True

def check_dependencies():
    """Verify all required dependencies are installed"""
    required = ['fastapi', 'google.generativeai', 'aiohttp', 'jwt']
    missing = []
    
    for package in required:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        logger.error(f"Missing dependencies: {', '.join(missing)}")
        logger.error("Run: pip install -r requirements.txt")
        return False
    
    logger.info("✓ All dependencies installed")
    return True

def initialize_app():
    """Initialize application"""
    logger.info("=" * 50)
    logger.info("Trade Opportunities API - Starting")
    logger.info("=" * 50)
    
    if not check_dependencies():
        sys.exit(1)
    
    gemini_ready = check_gemini_api()
    
    logger.info(f"Debug mode: {config.DEBUG}")
    logger.info(f"Server: {config.HOST}:{config.PORT}")
    logger.info("=" * 50)
    
    return gemini_ready

if __name__ == "__main__":
    initialize_app()
