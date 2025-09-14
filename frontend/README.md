# Hogwarts House Cup Leaderboard - Frontend

A production-ready React application for displaying real-time Hogwarts House Cup standings with WebSocket support, responsive design, and comprehensive error handling.

## Features

### Core Functionality
- **Real-time Updates**: WebSocket connection for live leaderboard updates
- **Time Windows**: View standings for 5 minutes, 1 hour, or all time
- **Manual Refresh**: Option to disable live updates and refresh manually
- **Responsive Design**: Optimized for desktop, tablet, and mobile devices

### Production-Ready Features
- **Error Boundaries**: Comprehensive error handling and recovery
- **Accessibility**: ARIA labels, keyboard navigation, screen reader support
- **Performance**: Memoized components, debounced actions, optimized re-renders
- **PWA Support**: Service worker, offline capabilities, installable app
- **SEO Optimized**: Meta tags, Open Graph, Twitter Cards
- **Cross-browser**: Tested on modern browsers with fallbacks

### Technical Features
- **WebSocket Management**: Auto-reconnection with exponential backoff
- **API Resilience**: Timeout handling, retry logic, graceful degradation
- **Loading States**: Skeleton screens and progress indicators
- **Connection Status**: Visual indicators for connection state
- **Error Recovery**: User-friendly error messages with retry options

## Technology Stack

- **React 18**: Latest React with concurrent features
- **Modern JavaScript**: ES2022+ features with Babel transpilation
- **CSS3**: Flexbox, Grid, Custom Properties, Media Queries
- **WebSocket API**: Native WebSocket with custom hooks
- **Service Worker**: Caching and offline support
- **PWA**: Progressive Web App capabilities

## Getting Started

### Prerequisites
- Node.js 16+ and npm
- Backend server running on port 8000

### Installation
```bash
cd frontend
npm install
```

### Development
```bash
npm start
```
Opens the app at http://localhost:3000 with hot reloading.

### Production Build
```bash
npm run build
```
Creates optimized production build in `build/` directory.



## Configuration

### Environment Variables
Configure the app using `.env` files:

- `.env` - Default configuration
- `.env.production` - Production overrides

Key variables:
- `REACT_APP_API_BASE_URL` - Backend API URL
- `REACT_APP_WS_URL` - WebSocket URL
- `REACT_APP_ENABLE_SERVICE_WORKER` - Enable PWA features

### API Integration
The app expects the backend to provide:
- `GET /api/leaderboard?window={5m|1h|all}` - Leaderboard data
- `WebSocket /ws` - Real-time updates

## Architecture

### Component Structure
```
App (Error Boundary)
├── ConnectionStatus
├── Header
├── Controls
│   ├── TimeWindowButtons
│   └── LiveToggle/RefreshButton
├── StatusDisplay
├── ErrorDisplay
└── Leaderboard
    └── HouseList
        └── HouseItem[]
```

### Custom Hooks
- `useWebSocket` - WebSocket connection management
- `useApi` - API calls with timeout and retry
- Error boundaries for component-level error handling

### State Management
- React hooks for local state
- Memoization for performance optimization
- Debounced actions for user interactions

## Performance Optimizations

### React Optimizations
- `useMemo` for expensive calculations
- `useCallback` for stable function references
- Component memoization where appropriate
- Lazy loading for code splitting (future enhancement)

### Network Optimizations
- Request deduplication
- Exponential backoff for retries
- Connection pooling for WebSocket
- Service worker caching

### UI/UX Optimizations
- Skeleton loading states
- Optimistic updates
- Debounced user interactions
- Smooth animations with `prefers-reduced-motion` support

## Accessibility

### WCAG 2.1 AA Compliance
- Semantic HTML structure
- ARIA labels and roles
- Keyboard navigation support
- Screen reader compatibility
- High contrast mode support
- Focus management

### Responsive Design
- Mobile-first approach
- Flexible layouts with CSS Grid/Flexbox
- Touch-friendly interactive elements
- Readable typography at all sizes

## Browser Support

### Modern Browsers (Full Support)
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

### Legacy Support
- Graceful degradation for older browsers
- Polyfills for missing features
- Fallback styles for unsupported CSS

## Deployment

### Static Hosting
The built app can be deployed to any static hosting service:
- Netlify
- Vercel
- AWS S3 + CloudFront
- GitHub Pages

### Docker
```dockerfile
FROM nginx:alpine
COPY build/ /usr/share/nginx/html/
COPY nginx.conf /etc/nginx/nginx.conf
EXPOSE 80
```

### Environment Setup
1. Update `.env.production` with production URLs
2. Configure CORS on the backend for your domain
3. Set up HTTPS for WebSocket connections (WSS)

## Monitoring and Analytics

### Error Tracking
- Error boundaries capture and report errors
- Console logging for debugging
- Optional integration with error reporting services

### Performance Monitoring
- Web Vitals tracking
- Bundle size analysis
- Runtime performance metrics

## Security Considerations

### Content Security Policy
Recommended CSP headers:
```
Content-Security-Policy: default-src 'self'; connect-src 'self' ws: wss:; style-src 'self' 'unsafe-inline'
```

### Data Validation
- Input sanitization
- XSS prevention
- CSRF protection (handled by backend)

## Troubleshooting

### Common Issues

**WebSocket Connection Fails**
- Check backend server is running
- Verify WebSocket URL in environment config
- Check browser console for connection errors

**App Won't Load**
- Clear browser cache
- Check for JavaScript errors in console
- Verify all dependencies are installed

**Performance Issues**
- Check network tab for slow requests
- Monitor React DevTools for unnecessary re-renders
- Verify service worker is caching properly

### Debug Mode
Set `NODE_ENV=development` for additional logging and debugging features.

## Contributing

### Code Style
- ESLint configuration for consistent code style
- Prettier for code formatting
- Conventional commits for git messages



## License

This project is part of the Hogwarts House Cup Leaderboard system.