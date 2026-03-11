"""
Agent Control Dashboard - Backend
FastAPI WebSocket server for real-time agent monitoring
"""

import asyncio
import json
import time
from typing import Dict, List, Set, Optional
from datetime import datetime
from dataclasses import dataclass, asdict
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn


@dataclass
class ConnectedAgent:
    """Represents a connected agent session"""
    session_id: str
    agent_name: str
    websocket: WebSocket
    connected_at: float
    last_ping: float
    state: str = "unknown"
    
    def to_dict(self) -> Dict:
        return {
            "session_id": self.session_id,
            "agent_name": self.agent_name,
            "connected_at": self.connected_at,
            "connected_since": time.time() - self.connected_at,
            "last_ping": self.last_ping,
            "state": self.state
        }


@dataclass
class DashboardClient:
    """Represents a connected dashboard client"""
    client_id: str
    websocket: WebSocket
    connected_at: float
    subscribed_sessions: Set[str]


class ConnectionManager:
    """Manages WebSocket connections for agents and dashboard clients"""
    
    def __init__(self):
        self.agents: Dict[str, ConnectedAgent] = {}
        self.dashboard_clients: Dict[str, DashboardClient] = {}
        self.message_history: List[Dict] = []
        self.max_history = 10000
        
        # State cache
        self.agent_states: Dict[str, Dict] = {}
        self.agent_logs: Dict[str, List[str]] = {}
        self.agent_alerts: Dict[str, List[Dict]] = {}
    
    async def connect_agent(self, websocket: WebSocket, session_id: str, agent_name: str):
        """Handle new agent connection"""
        await websocket.accept()
        
        agent = ConnectedAgent(
            session_id=session_id,
            agent_name=agent_name,
            websocket=websocket,
            connected_at=time.time(),
            last_ping=time.time()
        )
        
        self.agents[session_id] = agent
        
        # Initialize storage for this session
        if session_id not in self.agent_logs:
            self.agent_logs[session_id] = []
        if session_id not in self.agent_alerts:
            self.agent_alerts[session_id] = []
        
        print(f"[ACD] Agent connected: {agent_name} ({session_id})")
        
        # Notify all dashboard clients
        await self._broadcast_to_dashboards({
            "type": "agent_connected",
            "data": agent.to_dict()
        })
    
    async def disconnect_agent(self, session_id: str):
        """Handle agent disconnection"""
        if session_id in self.agents:
            agent = self.agents[session_id]
            print(f"[ACD] Agent disconnected: {agent.agent_name} ({session_id})")
            del self.agents[session_id]
            
            # Notify dashboard clients
            await self._broadcast_to_dashboards({
                "type": "agent_disconnected",
                "data": {"session_id": session_id}
            })
    
    async def connect_dashboard(self, websocket: WebSocket, client_id: str):
        """Handle new dashboard client connection"""
        await websocket.accept()
        
        client = DashboardClient(
            client_id=client_id,
            websocket=websocket,
            connected_at=time.time(),
            subscribed_sessions=set()
        )
        
        self.dashboard_clients[client_id] = client
        print(f"[ACD] Dashboard client connected: {client_id}")
        
        # Send current agent list
        await websocket.send_json({
            "type": "agent_list",
            "data": [agent.to_dict() for agent in self.agents.values()]
        })
    
    async def disconnect_dashboard(self, client_id: str):
        """Handle dashboard client disconnection"""
        if client_id in self.dashboard_clients:
            print(f"[ACD] Dashboard client disconnected: {client_id}")
            del self.dashboard_clients[client_id]
    
    async def handle_agent_message(self, session_id: str, message: Dict):
        """Process message from agent"""
        if session_id not in self.agents:
            return
        
        agent = self.agents[session_id]
        agent.last_ping = time.time()
        
        msg_type = message.get("type", "unknown")
        
        # Store in history
        self.message_history.append({
            "timestamp": time.time(),
            "session_id": session_id,
            "type": msg_type,
            "data": message
        })
        
        # Trim history
        if len(self.message_history) > self.max_history:
            self.message_history = self.message_history[-self.max_history:]
        
        # Process different message types
        if msg_type == "state_snapshot":
            self.agent_states[session_id] = message.get("data", {})
            agent.state = message.get("data", {}).get("state", "unknown")
        
        elif msg_type == "agent_connect":
            # Already handled in connect_agent
            pass
        
        elif msg_type in ["tool_start", "tool_end", "memory_access", "reasoning_start", "reasoning_end"]:
            # Forward telemetry events
            pass
        
        # Broadcast to subscribed dashboard clients
        await self._broadcast_to_dashboards({
            "type": "agent_update",
            "session_id": session_id,
            "agent_name": agent.agent_name,
            "message": message
        }, session_id)
    
    async def handle_dashboard_command(self, client_id: str, command: str, args: Dict):
        """Handle command from dashboard client"""
        if client_id not in self.dashboard_clients:
            return
        
        client = self.dashboard_clients[client_id]
        
        if command == "subscribe":
            session_id = args.get("session_id")
            if session_id:
                client.subscribed_sessions.add(session_id)
                print(f"[ACD] Client {client_id} subscribed to {session_id}")
        
        elif command == "unsubscribe":
            session_id = args.get("session_id")
            if session_id and session_id in client.subscribed_sessions:
                client.subscribed_sessions.remove(session_id)
        
        elif command in ["PAUSE", "RESUME", "CANCEL", "ADJUST_DEPTH", "TOGGLE_TOOL", "CLEAR_MEMORY", "EMERGENCY_STOP"]:
            # Forward control command to agent
            session_id = args.get("session_id")
            if session_id and session_id in self.agents:
                agent = self.agents[session_id]
                await agent.websocket.send_json({
                    "type": "command",
                    "command": command,
                    "args": args
                })
                print(f"[ACD] Command '{command}' sent to {session_id}")
    
    async def _broadcast_to_dashboards(self, message: Dict, target_session: str = None):
        """Broadcast message to all dashboard clients or subscribers"""
        disconnected = []
        
        for client_id, client in self.dashboard_clients.items():
            try:
                # If target_session specified, only send to subscribers
                if target_session and target_session not in client.subscribed_sessions:
                    continue
                
                await client.websocket.send_json(message)
            except Exception as e:
                print(f"[ACD] Failed to send to client {client_id}: {e}")
                disconnected.append(client_id)
        
        # Clean up disconnected clients
        for client_id in disconnected:
            await self.disconnect_dashboard(client_id)
    
    async def get_agent_history(self, session_id: str, limit: int = 100) -> List[Dict]:
        """Get message history for an agent"""
        history = [
            msg for msg in self.message_history
            if msg.get("session_id") == session_id
        ]
        return history[-limit:]
    
    async def cleanup_inactive(self, timeout: float = 60.0):
        """Clean up inactive connections"""
        now = time.time()
        
        # Check agents
        inactive_agents = [
            sid for sid, agent in self.agents.items()
            if now - agent.last_ping > timeout
        ]
        
        for sid in inactive_agents:
            print(f"[ACD] Agent timeout: {sid}")
            await self.disconnect_agent(sid)


# Create connection manager
manager = ConnectionManager()


# FastAPI application
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    print("[ACD] Agent Control Dashboard starting...")
    
    # Start cleanup task
    cleanup_task = asyncio.create_task(_cleanup_loop())
    
    yield
    
    # Shutdown
    print("[ACD] Shutting down...")
    cleanup_task.cancel()


async def _cleanup_loop():
    """Periodic cleanup of inactive connections"""
    while True:
        try:
            await asyncio.sleep(30)  # Check every 30 seconds
            await manager.cleanup_inactive(timeout=60)
        except asyncio.CancelledError:
            break
        except Exception as e:
            print(f"[ACD] Cleanup error: {e}")


app = FastAPI(
    title="Agent Control Dashboard",
    description="Real-time monitoring for OpenClaw agents",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Endpoints

@app.get("/")
async def root():
    return {
        "name": "Agent Control Dashboard",
        "version": "1.0.0",
        "status": "running",
        "connected_agents": len(manager.agents),
        "connected_dashboards": len(manager.dashboard_clients)
    }


@app.get("/api/agents")
async def list_agents():
    """List all connected agents"""
    return {
        "agents": [agent.to_dict() for agent in manager.agents.values()]
    }


@app.get("/api/agents/{session_id}/state")
async def get_agent_state(session_id: str):
    """Get current state of an agent"""
    if session_id not in manager.agent_states:
        return {"error": "Agent not found"}, 404
    
    return manager.agent_states[session_id]


@app.get("/api/agents/{session_id}/history")
async def get_agent_history(session_id: str, limit: int = 100):
    """Get event history for an agent"""
    history = await manager.get_agent_history(session_id, limit)
    return {"history": history}


# WebSocket Endpoints

@app.websocket("/ws/agent")
async def agent_websocket(websocket: WebSocket):
    """WebSocket endpoint for agents"""
    session_id = None
    agent_name = "unknown"
    
    try:
        # Wait for identification message
        await websocket.accept()
        
        try:
            ident_msg = await asyncio.wait_for(
                websocket.receive_json(),
                timeout=10.0
            )
            
            if ident_msg.get("type") == "agent_connect":
                session_id = ident_msg.get("session_id")
                agent_name = ident_msg.get("agent_name", "unknown")
            else:
                await websocket.close(code=4001, reason="Expected agent_connect message")
                return
                
        except asyncio.TimeoutError:
            await websocket.close(code=4002, reason="Identification timeout")
            return
        
        if not session_id:
            await websocket.close(code=4003, reason="Missing session_id")
            return
        
        # Register agent
        await manager.connect_agent(websocket, session_id, agent_name)
        
        # Handle messages
        while True:
            try:
                message = await websocket.receive_json()
                await manager.handle_agent_message(session_id, message)
            except WebSocketDisconnect:
                break
            except json.JSONDecodeError:
                print(f"[ACD] Invalid JSON from agent {session_id}")
            except Exception as e:
                print(f"[ACD] Error handling agent message: {e}")
    
    except Exception as e:
        print(f"[ACD] Agent WebSocket error: {e}")
    
    finally:
        if session_id:
            await manager.disconnect_agent(session_id)


@app.websocket("/ws/dashboard")
async def dashboard_websocket(websocket: WebSocket):
    """WebSocket endpoint for dashboard clients"""
    client_id = f"dashboard_{time.time()}_{id(websocket)}"
    
    try:
        await manager.connect_dashboard(websocket, client_id)
        
        # Handle messages
        while True:
            try:
                message = await websocket.receive_json()
                
                command = message.get("command")
                args = message.get("args", {})
                
                await manager.handle_dashboard_command(client_id, command, args)
                
            except WebSocketDisconnect:
                break
            except json.JSONDecodeError:
                print(f"[ACD] Invalid JSON from dashboard {client_id}")
            except Exception as e:
                print(f"[ACD] Error handling dashboard message: {e}")
    
    except Exception as e:
        print(f"[ACD] Dashboard WebSocket error: {e}")
    
    finally:
        await manager.disconnect_dashboard(client_id)


# Static files (for built frontend)
# app.mount("/static", StaticFiles(directory="static"), name="static")

# HTML for simple test page
@app.get("/test", response_class=HTMLResponse)
async def test_page():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>ACD Test</title>
        <style>
            body { font-family: monospace; background: #0a0a0a; color: #00ff00; padding: 20px; }
            h1 { color: #00ffff; }
            #log { border: 1px solid #333; padding: 10px; height: 400px; overflow-y: auto; }
            .connected { color: #00ff00; }
            .disconnected { color: #ff0000; }
            button { background: #003333; color: #00ffff; border: 1px solid #00ffff; padding: 10px; cursor: pointer; }
        </style>
    </head>
    <body>
        <h1>🛰️ Agent Control Dashboard - Test Page</h1>
        <p>WebSocket Status: <span id="status" class="disconnected">Disconnected</span></p>
        <button onclick="connect()">Connect</button>
        <button onclick="disconnect()">Disconnect</button>
        <h2>Event Log</h2>
        <div id="log"></div>
        
        <script>
            let ws = null;
            const log = document.getElementById('log');
            const status = document.getElementById('status');
            
            function addLog(msg) {
                const div = document.createElement('div');
                div.textContent = `[${new Date().toLocaleTimeString()}] ${msg}`;
                log.appendChild(div);
                log.scrollTop = log.scrollHeight;
            }
            
            function connect() {
                ws = new WebSocket('ws://localhost:8765/ws/dashboard');
                
                ws.onopen = () => {
                    status.textContent = 'Connected';
                    status.className = 'connected';
                    addLog('Connected to ACD');
                    
                    // Subscribe to all agents
                    ws.send(JSON.stringify({
                        command: 'subscribe',
                        args: { session_id: '*' }
                    }));
                };
                
                ws.onmessage = (event) => {
                    const data = JSON.parse(event.data);
                    addLog(JSON.stringify(data, null, 2).substring(0, 200));
                };
                
                ws.onclose = () => {
                    status.textContent = 'Disconnected';
                    status.className = 'disconnected';
                    addLog('Disconnected from ACD');
                };
                
                ws.onerror = (err) => {
                    addLog('Error: ' + err.message);
                };
            }
            
            function disconnect() {
                if (ws) {
                    ws.close();
                }
            }
        </script>
    </body>
    </html>
    """


def main():
    """Run the server"""
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8765,
        log_level="info"
    )


if __name__ == "__main__":
    main()
