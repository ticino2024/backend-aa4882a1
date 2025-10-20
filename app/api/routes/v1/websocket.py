"""WebSocket endpoints for real-time features."""

from typing import Dict, Set
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import json

from app.db.session import get_db
from app.db.models.user import User
from app.utils.security import verify_token

router = APIRouter()

# Connection manager for WebSocket connections
class ConnectionManager:
    """Manage WebSocket connections."""
    
    def __init__(self):
        # project_id -> set of websocket connections
        self.active_connections: Dict[str, Set[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, project_id: str):
        """Connect a websocket to a project room."""
        await websocket.accept()
        
        if project_id not in self.active_connections:
            self.active_connections[project_id] = set()
        
        self.active_connections[project_id].add(websocket)
    
    def disconnect(self, websocket: WebSocket, project_id: str):
        """Disconnect a websocket from a project room."""
        if project_id in self.active_connections:
            self.active_connections[project_id].discard(websocket)
            
            if not self.active_connections[project_id]:
                del self.active_connections[project_id]
    
    async def broadcast_to_project(self, project_id: str, message: dict):
        """Broadcast message to all connections in a project room."""
        if project_id in self.active_connections:
            disconnected = set()
            
            for connection in self.active_connections[project_id]:
                try:
                    await connection.send_json(message)
                except Exception:
                    disconnected.add(connection)
            
            # Remove disconnected connections
            for connection in disconnected:
                self.active_connections[project_id].discard(connection)


manager = ConnectionManager()


@router.websocket("/projects/{project_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    project_id: str,
    token: str = Query(..., description="JWT access token")
):
    """WebSocket endpoint for real-time project updates."""
    try:
        # Verify token
        user_id = verify_token(token)
        
        # Connect to project room
        await manager.connect(websocket, project_id)
        
        # Send welcome message
        await websocket.send_json({
            "type": "connection",
            "message": "Connected to project updates",
            "project_id": project_id
        })
        
        # Listen for messages
        while True:
            try:
                data = await websocket.receive_text()
                message_data = json.loads(data)
                
                # Broadcast to other connections in the same project
                await manager.broadcast_to_project(project_id, {
                    "type": "update",
                    "user_id": user_id,
                    "data": message_data
                })
            
            except WebSocketDisconnect:
                break
            except json.JSONDecodeError:
                await websocket.send_json({
                    "type": "error",
                    "message": "Invalid JSON format"
                })
            except Exception as e:
                await websocket.send_json({
                    "type": "error",
                    "message": str(e)
                })
    
    except Exception as e:
        await websocket.close(code=1008, reason=str(e))
    
    finally:
        manager.disconnect(websocket, project_id)
