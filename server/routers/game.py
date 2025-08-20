"""Game management API endpoints."""

import logging
from typing import Optional

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse

from server.models import (
    NewGameRequest, GameState, MoveRequest, MoveResponse,
    GameStatus, Color
)

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/new", response_model=GameState)
async def create_game(request: Request, game_request: NewGameRequest):
    """Create a new game."""
    engine_pool = request.app.state.engine_pool
    
    try:
        # Create new game
        game_id = engine_pool.create_game(
            fen=game_request.fen,
            player_color=game_request.player_color.value if game_request.player_color else "white",
            engine_settings=game_request.engine_settings.model_dump() if game_request.engine_settings else {}
        )
        
        # Get initial state
        status = engine_pool.get_game_status(game_id)
        
        return GameState(
            game_id=game_id,
            fen=status["fen"],
            pgn="",  # TODO: Implement PGN generation
            moves=status["moves"],
            status=GameStatus(status["status"]),
            turn=Color.WHITE if status["turn"] == "white" else Color.BLACK,
            in_check=status["in_check"],
            legal_moves=status["legal_moves"]
        )
        
    except Exception as e:
        logger.error(f"Error creating game: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{game_id}", response_model=GameState)
async def get_game(request: Request, game_id: str):
    """Get current game state."""
    engine_pool = request.app.state.engine_pool
    
    status = engine_pool.get_game_status(game_id)
    if "error" in status:
        raise HTTPException(status_code=404, detail=status["error"])
    
    instance = engine_pool.get_game(game_id)
    last_move = instance.moves[-1] if instance.moves else None
    
    return GameState(
        game_id=game_id,
        fen=status["fen"],
        pgn="",  # TODO: Implement PGN generation
        moves=status["moves"],
        status=GameStatus(status["status"]),
        turn=Color.WHITE if status["turn"] == "white" else Color.BLACK,
        in_check=status["in_check"],
        legal_moves=status["legal_moves"],
        last_move=last_move
    )


@router.post("/{game_id}/move", response_model=MoveResponse)
async def make_move(request: Request, game_id: str, move_request: MoveRequest):
    """Make a move in the game."""
    engine_pool = request.app.state.engine_pool
    
    # Check if game exists
    instance = engine_pool.get_game(game_id)
    if not instance:
        return MoveResponse(success=False, error="Game not found")
    
    # Make player's move
    success, error = engine_pool.make_move(game_id, move_request.move)
    if not success:
        return MoveResponse(success=False, error=error)
    
    # Get updated state
    status = engine_pool.get_game_status(game_id)
    
    # Check if game is over
    engine_move = None
    if status["status"] == "in_progress":
        # Get engine move if it's engine's turn
        current_turn = status["turn"]
        if ((instance.player_color == "white" and current_turn == "black") or
            (instance.player_color == "black" and current_turn == "white")):
            
            engine_move = engine_pool.get_engine_move(game_id)
            if engine_move:
                # Make engine move
                success, error = engine_pool.make_move(game_id, engine_move)
                if not success:
                    logger.error(f"Engine move failed: {error}")
                    engine_move = None
                else:
                    # Update status after engine move
                    status = engine_pool.get_game_status(game_id)
    
    # Build response
    game_state = GameState(
        game_id=game_id,
        fen=status["fen"],
        pgn="",
        moves=status["moves"],
        status=GameStatus(status["status"]),
        turn=Color.WHITE if status["turn"] == "white" else Color.BLACK,
        in_check=status["in_check"],
        legal_moves=status["legal_moves"],
        last_move=engine_move if engine_move else move_request.move
    )
    
    return MoveResponse(
        success=True,
        game_state=game_state,
        engine_move=engine_move
    )


@router.delete("/{game_id}")
async def delete_game(request: Request, game_id: str):
    """Delete a game."""
    engine_pool = request.app.state.engine_pool
    
    if engine_pool.delete_game(game_id):
        return {"message": "Game deleted successfully"}
    else:
        raise HTTPException(status_code=404, detail="Game not found")


@router.post("/{game_id}/resign")
async def resign_game(request: Request, game_id: str):
    """Resign from a game."""
    engine_pool = request.app.state.engine_pool
    
    instance = engine_pool.get_game(game_id)
    if not instance:
        raise HTTPException(status_code=404, detail="Game not found")
    
    # Mark game as resigned
    # TODO: Implement resignation tracking
    
    return {"message": "Game resigned", "winner": "engine"}