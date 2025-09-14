import aiosqlite
import asyncio
from datetime import datetime, timedelta, timezone
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, db_path: str = "hogwarts.db"):
        self.db_path = db_path
        
    async def init_db(self):
        """Initialize the database with required tables and indexes."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS house_events (
                    id TEXT PRIMARY KEY,
                    category TEXT NOT NULL,
                    points INTEGER NOT NULL,
                    timestamp TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create indexes for better query performance
            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_category_timestamp 
                ON house_events(category, timestamp)
            """)
            
            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_timestamp 
                ON house_events(timestamp)
            """)
            
            await db.commit()
            logger.info("Database initialized successfully")
    
    async def insert_event(self, event_data: dict) -> bool:
        """Insert a house points event into the database."""
        try:
            # Validate required fields
            required_fields = ["id", "category", "points", "timestamp"]
            for field in required_fields:
                if field not in event_data:
                    logger.error(f"Missing required field: {field}")
                    return False
            
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    INSERT OR REPLACE INTO house_events (id, category, points, timestamp)
                    VALUES (?, ?, ?, ?)
                """, (
                    event_data["id"],
                    event_data["category"],
                    event_data["points"],
                    event_data["timestamp"]
                ))
                await db.commit()
                logger.info(f"Successfully inserted event {event_data['id']}")
                return True
        except KeyError as e:
            logger.error(f"Missing key in event data: {e}")
            return False
        except Exception as e:
            logger.error(f"Error inserting event: {e}")
            return False
    
    async def get_leaderboard(self, window: str = "all") -> List[Dict]:
        """Get house totals for the specified time window."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                # Calculate time threshold based on window
                now = datetime.now(timezone.utc)
                
                if window == "5m":
                    threshold = now - timedelta(minutes=5)
                    where_clause = "WHERE timestamp >= ?"
                    params = [threshold.isoformat()]
                elif window == "1h":
                    threshold = now - timedelta(hours=1)
                    where_clause = "WHERE timestamp >= ?"
                    params = [threshold.isoformat()]
                else:  # all time
                    where_clause = ""
                    params = []
                
                query = f"""
                    SELECT category as house, COALESCE(SUM(points), 0) as total_points
                    FROM house_events
                    {where_clause}
                    GROUP BY category
                    ORDER BY total_points DESC
                """
                
                async with db.execute(query, params) as cursor:
                    results = await cursor.fetchall()
                
                # Ensure all houses are represented
                houses = ["Gryff", "Slyth", "Raven", "Huff"]
                house_totals = {row[0]: row[1] for row in results}
                
                leaderboard = []
                for house in houses:
                    leaderboard.append({
                        "house": house,
                        "total_points": house_totals.get(house, 0)
                    })
                
                # Sort by points descending
                leaderboard.sort(key=lambda x: x["total_points"], reverse=True)
                return leaderboard
                
        except Exception as e:
            logger.error(f"Error getting leaderboard: {e}")
            return []

# Global database instance
db = Database()