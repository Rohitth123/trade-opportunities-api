# Trade Opportunities API

A FastAPI service that analyzes market data and provides trade opportunity insights for specific sectors in India.

## Features

- **Market Analysis**: Analyze trade opportunities for any sector using Gemini AI
- **Real-time Data**: Web search integration for current market information
- **Authentication**: JWT-based authentication with guest access support
- **Rate Limiting**: Configurable rate limits for authenticated and guest users
- **Security**: Input validation, error handling, and secure API design
- **API Documentation**: Auto-generated OpenAPI documentation

## Quick Start

### Prerequisites

- Python 3.8+
- Google Gemini API key (free account available)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd trade-opportunities-api
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

5. Run the server:
```bash
python main.py
```

The API will be available at `http://localhost:8000`

## API Documentation

### Interactive Documentation
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Authentication

#### Login
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

**Default Credentials:**
- Username: `admin`
- Password: `admin123`

#### Response
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "username": "admin"
}
```

### Market Analysis Endpoint

#### Guest Access (No Authentication)
```bash
curl "http://localhost:8000/analyze/pharmaceuticals"
```

#### Authenticated Request
```bash
curl "http://localhost:8000/analyze/pharmaceuticals?token=<your_token>"
```

#### Response
```json
{
  "sector": "pharmaceuticals",
  "report": "# Trade Opportunities Analysis: Pharmaceuticals Sector in India\n\n## Sector Overview\n...",
  "timestamp": "2025-01-01T12:00:00.000000",
  "status": "success"
}
```

### Available Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check |
| GET | `/health` | Detailed health status |
| POST | `/auth/login` | User authentication |
| GET | `/analyze/{sector}` | Analyze sector opportunities |

## Rate Limiting

Rate limits are applied per user to prevent abuse:

- **Guest Users**: 5 requests per hour
- **Authenticated Users**: 20 requests per hour

Rate limit exceeded response:
```json
{
  "error": "Rate limit exceeded. Please try again later.",
  "status": "error"
}
```

## System Architecture

### Components

1. **FastAPI Server** (`main.py`)
   - RESTful API endpoints
   - Request validation
   - Error handling
   - Session management

2. **Authentication** (`auth.py`)
   - JWT token generation
   - Token verification
   - User session management

3. **Rate Limiting** (`rate_limiter.py`)
   - Request throttling
   - Per-user limit tracking
   - Configurable limits

4. **Search Engine** (`search_engine.py`)
   - Web search integration (DuckDuckGo)
   - Market data collection
   - Result parsing and formatting

5. **Market Analyzer** (`market_analyzer.py`)
   - Gemini API integration
   - AI-powered analysis
   - Markdown report generation

### Data Flow

```
Client Request
    ↓
Authentication & Rate Limiting
    ↓
Input Validation
    ↓
Web Search (Market Data)
    ↓
Gemini Analysis
    ↓
Markdown Report Generation
    ↓
Response to Client
```

## Configuration

### Environment Variables

```
SECRET_KEY          # JWT secret key (change in production)
TOKEN_EXPIRE_MINUTES # Token expiration time
GEMINI_API_KEY      # Google Gemini API key
HOST                # Server host (default: 0.0.0.0)
PORT                # Server port (default: 8000)
```

## Error Handling

The API returns consistent error responses:

```json
{
  "error": "Error message",
  "status": "error",
  "timestamp": "2025-01-01T12:00:00.000000"
}
```

### Common Error Codes

| Status | Error | Cause |
|--------|-------|-------|
| 400 | Bad Request | Invalid sector name or parameters |
| 401 | Unauthorized | Invalid or expired token |
| 404 | Not Found | No market data for sector |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Server-side processing error |

## Usage Examples

### Example 1: Analyze Pharmaceuticals Sector (Guest)

```bash
curl "http://localhost:8000/analyze/pharmaceuticals"
```

### Example 2: Analyze Technology Sector (Authenticated)

```bash
# Step 1: Login
TOKEN=$(curl -s -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}' \
  | jq -r '.access_token')

# Step 2: Analyze with token
curl "http://localhost:8000/analyze/technology?token=$TOKEN"
```

### Example 3: Agriculture Sector Analysis

```bash
curl "http://localhost:8000/analyze/agriculture"
```

## Security Considerations

1. **Change Default Credentials**: Update admin credentials in authentication logic
2. **Secure API Key**: Store GEMINI_API_KEY in secure environment variables
3. **Enable HTTPS**: Use HTTPS in production
4. **Rate Limiting**: Adjust limits based on your requirements
5. **Input Validation**: All inputs are validated for length and format
6. **Error Messages**: Minimal error details to prevent information leakage

## Development

### Async Handling
The API uses async/await for non-blocking operations:
- Concurrent request handling
- Non-blocking web searches
- Efficient AI API calls

### Logging
Comprehensive logging for debugging:
```python
logger.info("Analysis requested for sector: pharmaceuticals by user: admin")
logger.error("Gemini API error: API key not configured")
```

View logs in console output during development.

## Deployment

### Local Deployment
```bash
python main.py
```

### Production Deployment (Gunicorn)
```bash
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app
```

### Docker Deployment
Create `Dockerfile`:
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t trade-api .
docker run -p 8000:8000 -e GEMINI_API_KEY=your_key trade-api
```

## Troubleshooting

### Issue: Gemini API Key Not Found
**Solution**: Ensure `GEMINI_API_KEY` is set in `.env` file

### Issue: Rate Limit Exceeded
**Solution**: 
- Wait for the rate limit window to reset
- Authenticate for higher limits (20 vs 5 requests/hour)
- Contact admin to increase limits

### Issue: No Search Results
**Solution**:
- Verify sector name is valid
- Check internet connection
- DuckDuckGo API may be temporarily unavailable

## Performance Metrics

- **Request Processing**: ~2-5 seconds (includes web search + AI analysis)
- **Concurrent Requests**: Handles multiple requests efficiently with async/await
- **Memory**: Minimal footprint with in-memory storage
- **Rate Limiter**: O(1) request checking time

## Time Allocation

- **Setup**: 0.25 hours
- **Core API**: 0.25 hours
- **Search Integration**: 0.2 hours
- **Gemini Integration**: 0.2 hours
- **Authentication & Rate Limiting**: 0.15 hours
- **Documentation**: 0.25 hours
- **Total**: ~1.5 hours (within 0-1 day requirement)

## License

MIT License

## Support

For issues or questions, please create an issue in the repository or contact the development team.
"""
