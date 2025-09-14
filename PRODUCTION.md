# Production Deployment Configuration

## Environment Variables
# Set these environment variables for production deployment

# Backend Configuration
FASTAPI_ENV=production
LOG_LEVEL=INFO
DATABASE_PATH=/app/data/hogwarts.db
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
API_HOST=0.0.0.0
API_PORT=8000

# Frontend Configuration (for build)
REACT_APP_API_BASE_URL=https://api.yourdomain.com
REACT_APP_WS_URL=wss://api.yourdomain.com/ws

## Security Considerations

1. **HTTPS/WSS**: Ensure all connections use HTTPS/WSS in production
2. **CORS**: Configure proper CORS origins
3. **Rate Limiting**: Consider adding rate limiting to API endpoints
4. **Authentication**: Add authentication if needed
5. **Input Validation**: Already implemented with Pydantic models
6. **Error Handling**: Production-safe error messages (no stack traces)

## Performance Optimizations

1. **Database**: 
   - Indexes are already configured for optimal queries
   - Consider connection pooling for high load
   
2. **WebSocket**:
   - Connection limits may need to be configured
   - Consider using Redis for multi-instance deployments
   
3. **Frontend**:
   - Production build includes optimizations
   - Service worker for caching
   
## Monitoring

1. **Logging**: Structured logging is configured
2. **Health Checks**: Add /health endpoint
3. **Metrics**: Consider adding metrics collection
4. **Error Tracking**: Integrate with error tracking service

## Docker Deployment

See docker-compose.yml for containerized deployment option.