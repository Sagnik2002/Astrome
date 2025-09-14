from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import logging
import asyncio
import json
import subprocess
import sys
from contextlib import asynccontextmanager

from .models import HouseEvent, LeaderboardResponse
from .database import db
from .websocket import manager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await db.init_db()
    yield
    # Shutdown
    pass

app = FastAPI(
    title="Hogwarts House Cup Leaderboard",
    description="Real-time leaderboard for Hogwarts house points",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.get("/")
async def root():
    return {"message": "Hogwarts House Cup Leaderboard API", "status": "running"}

@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring."""
    try:
        # Test database connectivity
        await db.get_leaderboard("all")
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "version": "1.0.0",
            "services": {
                "database": "operational",
                "websocket": "operational" if len(manager.active_connections) >= 0 else "degraded"
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unavailable")

@app.get("/api/leaderboard")
async def get_leaderboard(window: str = "all"):
    """Get house leaderboard for specified time window."""
    if window not in ["5m", "1h", "all"]:
        raise HTTPException(status_code=400, detail="Invalid window. Use '5m', '1h', or 'all'")
    
    try:
        leaderboard = await db.get_leaderboard(window)
        return LeaderboardResponse(
            leaderboard=leaderboard,
            window=window,
            last_updated=datetime.now()
        )
    except Exception as e:
        logger.error(f"Error getting leaderboard: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/api/events")
async def create_event(event: HouseEvent):
    """Create a new house points event."""
    try:
        event_data = event.model_dump()
        success = await db.insert_event(event_data)
        
        if success:
            logger.info(f"Event created: {event.category} +{event.points} points")
            
            # Broadcast updates to all connected clients for all time windows
            try:
                for window in ["all", "5m", "1h"]:
                    leaderboard = await db.get_leaderboard(window)
                    await manager.send_leaderboard_update(leaderboard, window)
            except Exception as broadcast_error:
                logger.warning(f"Failed to broadcast updates: {broadcast_error}")
                # Don't fail the API call if broadcast fails
            
            return {
                "message": "Event created successfully", 
                "event_id": event.id,
                "house": event.category,
                "points": event.points
            }
        else:
            logger.error(f"Database insertion failed for event {event.id}")
            raise HTTPException(status_code=500, detail="Failed to create event")
            
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating event: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates."""
    await manager.connect(websocket)
    try:
        # Send initial leaderboard data
        leaderboard = await db.get_leaderboard("all")
        await websocket.send_text(json.dumps({
            "type": "leaderboard_update",
            "data": {
                "leaderboard": leaderboard,
                "window": "all",
                "timestamp": datetime.now().isoformat()
            }
        }))
        
        # Keep connection alive
        while True:
            try:
                # Wait for client messages (ping/pong, window changes, etc.)
                data = await websocket.receive_text()
                message = json.loads(data)
                
                if message.get("type") == "get_leaderboard":
                    window = message.get("window", "all")
                    leaderboard = await db.get_leaderboard(window)
                    await websocket.send_text(json.dumps({
                        "type": "leaderboard_update",
                        "data": {
                            "leaderboard": leaderboard,
                            "window": window,
                            "timestamp": datetime.now().isoformat()
                        }
                    }))
                    
            except WebSocketDisconnect:
                break
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                break
                
    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect(websocket)