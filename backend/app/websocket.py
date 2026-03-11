import asyncio
import json
from typing import Dict, Set, List, Callable
from fastapi import WebSocket, WebSocketDisconnect
from datetime import datetime
import structlog

logger = structlog.get_logger()

class WebSocketManager:
    """Manages WebSocket connections for real-time dashboard updates"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.agent_subscribers: Dict[str, Set[str]] = {}  # agent_id -> set of connection_ids
        self.connection_agents: Dict[str, str] = {}  # connection_id -> agent_id
        
    async def connect(self, websocket: WebSocket, connection_id: str, agent_id: str = "*"):
        """Accept a new WebSocket connection"""
        await websocket.accept()
        self.active_connections[connection_id] = websocket
        self.connection_agents[connection_id] = agent_id
        
        if agent_id not in self.agent_subscribers:
            self.agent_subscribers[agent_id] = set()
        self.agent_subscribers[agent_id].add(connection_id)
        
        logger.info(f"WebSocket connected: {connection_id} for agent: {agent_id}")
        
        # Send initial connection confirmation
        await self.send_message(connection_id, {
            "type": "connection_established",
            "connection_id": connection_id,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def disconnect(self, connection_id: str):
        """Remove a WebSocket connection"""
        if connection_id in self.active_connections:
            del self.active_connections[connection_id]
        
        agent_id = self.connection_agents.get(connection_id)
        if agent_id and agent_id in self.agent_subscribers:
            self.agent_subscribers[agent_id].discard(connection_id)
        
        if connection_id in self.connection_agents:
            del self.connection_agents[connection_id]
        
        logger.info(f"WebSocket disconnected: {connection_id}")
    
    async def send_message(self, connection_id: str, message: dict):
        """Send message to a specific connection"""
        if connection_id in self.active_connections:
            try:
                websocket = self.active_connections[connection_id]
                await websocket.send_json(message)
            except Exception as e:
                logger.error(f"Error sending message to {connection_id}: {e}")
                self.disconnect(connection_id)
    
    async def broadcast_to_agent(self, agent_id: str, message: dict):
        """Broadcast message to all subscribers of an agent"""
        # Send to specific agent subscribers
        if agent_id in self.agent_subscribers:
            for connection_id in self.agent_subscribers[agent_id]:
                await self.send_message(connection_id, message)
        
        # Also send to wildcard subscribers (all agents)
        if "*" in self.agent_subscribers:
            for connection_id in self.agent_subscribers["*"]:
                await self.send_message(connection_id, message)
    
    async def broadcast_to_all(self, message: dict):
        """Broadcast message to all connected clients"""
        disconnected = []
        for connection_id, websocket in self.active_connections.items():
            try:
                await websocket.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to {connection_id}: {e}")
                disconnected.append(connection_id)
        
        # Clean up disconnected clients
        for connection_id in disconnected:
            self.disconnect(connection_id)

# Global WebSocket manager instance
ws_manager = WebSocketManager()
