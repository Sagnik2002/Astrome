import { useState, useEffect, useCallback, useMemo, useRef } from 'react';
import { ErrorBoundary } from 'react-error-boundary';
import './App.css';

// Constants
const HOUSE_CONFIG = {
  'Gryff': { icon: '🦁', name: 'Gryffindor', className: 'gryff' },
  'Slyth': { icon: '🐍', name: 'Slytherin', className: 'slyth' },
  'Raven': { icon: '🦅', name: 'Ravenclaw', className: 'raven' },
  'Huff': { icon: '🦡', name: 'Hufflepuff', className: 'huff' }
};

const TIME_WINDOWS = [
  { key: '5m', label: '5 Minutes' },
  { key: '1h', label: '1 Hour' },
  { key: 'all', label: 'All Time' }
];

const WS_RECONNECT_INTERVAL = 3000;
const API_TIMEOUT = 10000;

// Error Fallback Component
function ErrorFallback({ error, resetErrorBoundary }) {
  return (
    <div className="error-boundary">
      <h2>🚨 Something went wrong</h2>
      <p>{error.message}</p>
      <button onClick={resetErrorBoundary} className="retry-button">
        Try again
      </button>
    </div>
  );
}

// Custom hook for WebSocket management
function useWebSocket(url, onMessage, enabled = true) {
  const [connectionStatus, setConnectionStatus] = useState('disconnected');
  const wsRef = useRef(null);
  const reconnectTimeoutRef = useRef(null);
  const reconnectAttemptsRef = useRef(0);
  const maxReconnectAttempts = 5;

  const connect = useCallback(() => {
    if (!enabled || wsRef.current?.readyState === WebSocket.OPEN) return;

    try {
      const ws = new WebSocket(url);
      wsRef.current = ws;

      ws.onopen = () => {
        console.log('WebSocket connected');
        setConnectionStatus('connected');
        reconnectAttemptsRef.current = 0;
      };

      ws.onmessage = onMessage;

      ws.onclose = () => {
        console.log('WebSocket disconnected');
        setConnectionStatus('disconnected');
        
        if (enabled && reconnectAttemptsRef.current < maxReconnectAttempts) {
          reconnectAttemptsRef.current++;
          reconnectTimeoutRef.current = setTimeout(() => {
            connect();
          }, WS_RECONNECT_INTERVAL * reconnectAttemptsRef.current);
        }
      };

      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        setConnectionStatus('error');
      };

    } catch (error) {
      console.error('Failed to create WebSocket:', error);
      setConnectionStatus('error');
    }
  }, [url, onMessage, enabled]);

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
    }
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
    setConnectionStatus('disconnected');
  }, []);

  const sendMessage = useCallback((message) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message));
      return true;
    }
    return false;
  }, []);

  useEffect(() => {
    if (enabled) {
      connect();
    } else {
      disconnect();
    }

    return () => {
      disconnect();
    };
  }, [enabled, connect, disconnect]);

  return { connectionStatus, sendMessage, connect, disconnect };
}

// Custom hook for API calls with timeout and retry
function useApi() {
  const fetchWithTimeout = useCallback(async (url, options = {}) => {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), API_TIMEOUT);

    try {
      const response = await fetch(url, {
        ...options,
        signal: controller.signal,
      });
      clearTimeout(timeoutId);

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      clearTimeout(timeoutId);
      if (error.name === 'AbortError') {
        throw new Error('Request timeout');
      }
      throw error;
    }
  }, []);

  return { fetchWithTimeout };
}

function App() {
  const [leaderboard, setLeaderboard] = useState([]);
  const [currentWindow, setCurrentWindow] = useState('all');
  const [liveUpdates, setLiveUpdates] = useState(true);
  const [lastUpdated, setLastUpdated] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [retryCount, setRetryCount] = useState(0);
  
  const { fetchWithTimeout } = useApi();

  // WebSocket URL with proper protocol detection
  const wsUrl = useMemo(() => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const host = window.location.hostname;
    const port = window.location.hostname === 'localhost' ? '8000' : window.location.port;
    return `${protocol}//${host}:${port}/ws`;
  }, []);

  // Handle WebSocket messages
  const handleWebSocketMessage = useCallback((event) => {
    try {
      const message = JSON.parse(event.data);
      
      if (message.type === 'leaderboard_update') {
        const { leaderboard: newLeaderboard, window, timestamp } = message.data;
        
        // Only update if it's for the current window
        if (window === currentWindow) {
          setLeaderboard(newLeaderboard || []);
          setLastUpdated(new Date(timestamp));
          setLoading(false);
          setError(null);
        }
      }
    } catch (err) {
      console.error('Error parsing WebSocket message:', err);
      setError('Invalid data received from server');
    }
  }, [currentWindow]);

  // WebSocket connection
  const { connectionStatus, sendMessage } = useWebSocket(
    wsUrl,
    handleWebSocketMessage,
    liveUpdates
  );

  // Fetch leaderboard data from API with retry logic
  const fetchLeaderboard = useCallback(async (window = currentWindow, attempt = 0) => {
    const maxRetries = 3;
    
    try {
      setLoading(true);
      setError(null);
      
      const data = await fetchWithTimeout(`/api/leaderboard?window=${window}`);
      
      setLeaderboard(data.leaderboard || []);
      setLastUpdated(new Date(data.last_updated));
      setRetryCount(0);
    } catch (err) {
      console.error('Error fetching leaderboard:', err);
      
      if (attempt < maxRetries) {
        // Exponential backoff retry
        const delay = Math.pow(2, attempt) * 1000;
        setTimeout(() => {
          fetchLeaderboard(window, attempt + 1);
        }, delay);
        setError(`Retrying... (${attempt + 1}/${maxRetries})`);
      } else {
        setError(`Failed to load data: ${err.message}`);
        setRetryCount(prev => prev + 1);
      }
    } finally {
      setLoading(false);
    }
  }, [currentWindow, fetchWithTimeout]);

  // Request initial data when WebSocket connects or window changes
  useEffect(() => {
    if (liveUpdates && connectionStatus === 'connected') {
      sendMessage({
        type: 'get_leaderboard',
        window: currentWindow
      });
    }
  }, [liveUpdates, connectionStatus, currentWindow, sendMessage]);

  // Handle window change with debouncing
  const handleWindowChange = useCallback((window) => {
    setCurrentWindow(window);
    setLoading(true);
    
    if (liveUpdates && connectionStatus === 'connected') {
      // Request new data via WebSocket
      sendMessage({
        type: 'get_leaderboard',
        window: window
      });
    } else {
      // Fetch via API
      fetchLeaderboard(window);
    }
  }, [liveUpdates, connectionStatus, sendMessage, fetchLeaderboard]);

  // Handle live updates toggle
  const handleLiveToggle = useCallback(() => {
    setLiveUpdates(prev => {
      const newValue = !prev;
      if (!newValue) {
        // Switching to manual mode - fetch current data
        fetchLeaderboard();
      }
      return newValue;
    });
  }, [fetchLeaderboard]);

  // Manual refresh function
  const handleRefresh = useCallback(() => {
    fetchLeaderboard();
  }, [fetchLeaderboard]);

  // Initial data load
  useEffect(() => {
    if (!liveUpdates) {
      fetchLeaderboard();
    }
  }, [fetchLeaderboard, liveUpdates]);

  // Memoized formatted date
  const formattedLastUpdated = useMemo(() => {
    if (!lastUpdated) return '';
    return lastUpdated.toLocaleTimeString();
  }, [lastUpdated]);

  // Memoized current window label
  const currentWindowLabel = useMemo(() => {
    return TIME_WINDOWS.find(w => w.key === currentWindow)?.label;
  }, [currentWindow]);

  // Connection status display
  const connectionStatusDisplay = useMemo(() => {
    switch (connectionStatus) {
      case 'connected':
        return { icon: '🟢', text: 'Live', className: 'connected' };
      case 'error':
        return { icon: '🟠', text: 'Error', className: 'error' };
      default:
        return { icon: '🔴', text: 'Offline', className: 'disconnected' };
    }
  }, [connectionStatus]);

  return (
    <ErrorBoundary FallbackComponent={ErrorFallback}>
      <div className="app">
        <div className={`connection-status ${connectionStatusDisplay.className}`}>
          {connectionStatusDisplay.icon} {connectionStatusDisplay.text}
        </div>

        <header className="header">
          <h1 className="title">🏰 Hogwarts House Cup</h1>
          <p className="subtitle">Live Leaderboard</p>
        </header>

        <nav className="controls" role="navigation" aria-label="Leaderboard controls">
          <div className="time-window-buttons" role="group" aria-label="Time window selection">
            {TIME_WINDOWS.map(window => (
              <button
                key={window.key}
                className={`time-button ${currentWindow === window.key ? 'active' : ''}`}
                onClick={() => handleWindowChange(window.key)}
                disabled={loading}
                aria-pressed={currentWindow === window.key}
                aria-label={`Show ${window.label} leaderboard`}
              >
                {window.label}
              </button>
            ))}
          </div>

          <div className="control-buttons">
            <button
              className={`live-toggle ${liveUpdates ? 'active' : 'inactive'}`}
              onClick={handleLiveToggle}
              disabled={loading}
              aria-label={liveUpdates ? 'Stop live updates' : 'Start live updates'}
            >
              {liveUpdates ? '⏸️ Stop Updates' : '▶️ Start Updates'}
            </button>

            {!liveUpdates && (
              <button
                className="refresh-button"
                onClick={handleRefresh}
                disabled={loading}
                aria-label="Refresh leaderboard"
              >
                🔄 Refresh
              </button>
            )}
          </div>
        </nav>

        {formattedLastUpdated && (
          <div className="status" aria-live="polite">
            Last updated: {formattedLastUpdated}
          </div>
        )}

        {error && (
          <div className="error" role="alert" aria-live="assertive">
            <span className="error-icon">⚠️</span>
            {error}
            {retryCount > 0 && (
              <button 
                className="retry-button" 
                onClick={handleRefresh}
                disabled={loading}
              >
                Retry
              </button>
            )}
          </div>
        )}

        <main className="leaderboard">
          <h2 className="leaderboard-header">
            House Standings
            {currentWindow !== 'all' && ` (${currentWindowLabel})`}
          </h2>

          {loading ? (
            <div className="loading" aria-live="polite">
              <div className="loading-spinner" aria-hidden="true"></div>
              Loading leaderboard...
            </div>
          ) : leaderboard.length === 0 ? (
            <div className="empty-state">
              <p>No data available for the selected time period.</p>
              <button onClick={handleRefresh} className="retry-button">
                Try Again
              </button>
            </div>
          ) : (
            <div className="house-list" role="list">
              {leaderboard.map((house, index) => {
                const config = HOUSE_CONFIG[house.house];
                return (
                  <div
                    key={house.house}
                    className={`house-item ${config?.className || ''}`}
                    role="listitem"
                  >
                    <div className="house-info">
                      <div className="rank" aria-label={`Rank ${index + 1}`}>
                        #{index + 1}
                      </div>
                      <div className="house-icon" aria-hidden="true">
                        {config?.icon || '🏠'}
                      </div>
                      <div className="house-name">
                        {config?.name || house.house}
                      </div>
                    </div>
                    <div className="house-points" aria-label={`${house.total_points} points`}>
                      {house.total_points.toLocaleString()} pts
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </main>
      </div>
    </ErrorBoundary>
  );
}

// Wrap App with error boundary for production
function AppWithErrorBoundary() {
  return (
    <ErrorBoundary FallbackComponent={ErrorFallback}>
      <App />
    </ErrorBoundary>
  );
}

export default AppWithErrorBoundary;