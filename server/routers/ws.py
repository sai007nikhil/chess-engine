"""WebSocket endpoints for real-time communication."""

import json
import logging
import asyncio
from typing import Dict, Set

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from server.models import WebSocketMessage, WebSocketCommand

logger = logging.getLogger(__name__)
router = APIRouter()

# Active WebSocket connections
connections: Dict[str, Set[WebSocket]] = {}


@router.websocket("/game/{game_id}")
async def websocket_game(websocket: WebSocket, game_id: str):
    """WebSocket endpoint for real-time game updates."""
    await websocket.accept()
    
    # Add connection to game room
    if game_id not in connections:
        connections[game_id] = set()
    connections[game_id].add(websocket)
    
    try:
        # Send initial game state
        engine_pool = websocket.app.state.engine_pool
        status = engine_pool.get_game_status(game_id)
        
        if "error" not in status:
            await websocket.send_json({
                "type": "game_state",
                "data": status
            })
        
        # Handle incoming messages
        while True:
            data = await websocket.receive_text()
            
            try:
                message = json.loads(data)
                command = WebSocketCommand(**message)
                
                # Process command
                response = await process_websocket_command(
                    engine_pool, game_id, command
                )
                
                # Send response to all connected clients
                await broadcast_to_game(game_id, response)
                
            except json.JSONDecodeError:
                await websocket.send_json({
                    "type": "error",
                    "data": {"message": "Invalid JSON"}
                })
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                await websocket.send_json({
                    "type": "error",
                    "data": {"message": str(e)}
                })
                
    except WebSocketDisconnect:
        # Remove connection
        connections[game_id].discard(websocket)
        if not connections[game_id]:
            del connections[game_id]
        logger.info(f"WebSocket disconnected from game {game_id}")


@router.websocket("/analysis")
async def websocket_analysis(websocket: WebSocket):
    """WebSocket endpoint for position analysis."""
    await websocket.accept()
    
    try:
        while True:
            data = await websocket.receive_text()
            
            try:
                message = json.loads(data)
                
                # Analyze position
                if message.get("type") == "analyze":
                    fen = message.get("fen")
                    depth = message.get("depth", 10)
                    
                    # Create state and analyze
                    from engine.state import GameState
                    from engine.search import search
                    
                    state = GameState()
                    state.from_fen(fen)
                    
                    # Start analysis in background
                    result = await asyncio.get_event_loop().run_in_executor(
                        None, search, state, depth
                    )
                    
                    # Send result
                    await websocket.send_json({
                        "type": "analysis_result",
                        "data": {
                            "fen": fen,
                            "best_move": result.best_move.to_uci() if result.best_move else None,
                            "score": result.score / 100.0,  # Convert to pawns
                            "depth": result.depth,
                            "nodes": result.nodes,
                            "pv": [m.to_uci() for m in result.pv]
                        }
                    })
                    
            except Exception as e:
                logger.error(f"Analysis WebSocket error: {e}")
                await websocket.send_json({
                    "type": "error",
                    "data": {"message": str(e)}
                })
                
    except WebSocketDisconnect:
        logger.info("Analysis WebSocket disconnected")


async def process_websocket_command(engine_pool, game_id: str, command: WebSocketCommand) -> dict:
    """Process a WebSocket command."""
    
    if command.command == "move":
        # Make a move
        move_uci = command.data.get("move")
        if not move_uci:
            return {
                "type": "error",
                "data": {"message": "Move not provided"}
            }
        
        success, error = engine_pool.make_move(game_id, move_uci)
        if not success:
            return {
                "type": "error",
                "data": {"message": error}
            }
        
        # Get updated state
        status = engine_pool.get_game_status(game_id)
        
        # Check if engine should move
        instance = engine_pool.get_game(game_id)
        engine_move = None
        
        if status["status"] == "in_progress":
            current_turn = status["turn"]
            if ((instance.player_color == "white" and current_turn == "black") or
                (instance.player_color == "black" and current_turn == "white")):
                
                # Get engine move
                engine_move = engine_pool.get_engine_move(game_id)
                if engine_move:
                    engine_pool.make_move(game_id, engine_move)
                    status = engine_pool.get_game_status(game_id)
        
        return {
            "type": "move_made",
            "data": {
                "player_move": move_uci,
                "engine_move": engine_move,
                "game_state": status
            }
        }
    
    elif command.command == "resign":
        # Handle resignation
        return {
            "type": "game_over",
            "data": {
                "reason": "resignation",
                "winner": "engine"
            }
        }
    
    elif command.command == "request_hint":
        # Get best move as hint
        best_move = engine_pool.get_engine_move(game_id)
        return {
            "type": "hint",
            "data": {"move": best_move}
        }
    
    else:
        return {
            "type": "error",
            "data": {"message": f"Unknown command: {command.command}"}
        }


async def broadcast_to_game(game_id: str, message: dict):
    """Broadcast message to all connections in a game room."""
    if game_id in connections:
        disconnected = set()
        
        for websocket in connections[game_id]:
            try:
                await websocket.send_json(message)
            except:
                disconnected.add(websocket)
        
        # Remove disconnected clients
        connections[game_id] -= disconnected