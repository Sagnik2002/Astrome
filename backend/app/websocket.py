import asyncio
import json
import logging
from typing import Set
from fastapi import WebSocket, WebSocketDisconnect
from datetime import datetime

logger = logging.getLogger(__name__)

class ConnectionManager:
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)
        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients."""
        if not self.active_connections:
            return
            
        message_str = json.dumps(message)
        disconnected = set()
        
        for connection in self.active_connections.copy():
            try:
                await connection.send_text(message_str)
            except Exception as e:
                logger.warning(f"Failed to send message to client: {e}")
                disconnected.add(connection)
        
        # Remove disconnected clients
        for connection in disconnected:
            self.disconnect(connection)
    
    async def send_leaderboard_update(self, leaderboard_data: list, window: str = "all"):
        """Send leaderboard update to all connected clients."""
        try:
            message = {
                "type": "leaderboard_update",
                "data": {
                    "leaderboard": leaderboard_data or [],
                    "window": window,
                    "timestamp": datetime.now().isoformat()
                }
            }
            await self.broadcast(message)
            logger.debug(f"Sent leaderboard update for window '{window}' to {len(self.active_connections)} clients")
        except Exception as e:
            logger.error(f"Failed to send leaderboard update: {e}")

# Global connection manager
manager = ConnectionManager()