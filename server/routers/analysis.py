"""Position analysis API endpoints."""

import logging
import time
from typing import List

from fastapi import APIRouter, HTTPException

from engine.state import GameState
from engine.search import search
from engine.movegen import generate_legal_moves, is_in_check, is_checkmate, is_stalemate
from engine.eval import evaluate
from server.models import (
    AnalysisRequest, AnalysisResponse, AnalysisLine,
    PerftRequest, PerftResponse
)

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/position", response_model=AnalysisResponse)
async def analyze_position(request: AnalysisRequest):
    """Analyze a chess position."""
    try:
        # Parse FEN
        state = GameState()
        state.from_fen(request.fen)
        
        # Get legal moves
        legal_moves = generate_legal_moves(state)
        legal_moves_uci = [move.to_uci() for move in legal_moves]
        
        # Check position status
        in_check = is_in_check(state, state.side_to_move)
        checkmate = is_checkmate(state)
        stalemate = is_stalemate(state)
        
        # Analyze position
        lines = []
        
        # For now, we only support single PV (multipv=1)
        # TODO: Implement multi-PV search
        result = search(state, depth=request.depth or 5)
        
        if result.best_move:
            # Convert score to pawns (centipawns to pawns)
            score_pawns = result.score / 100.0
            
            # Build PV in UCI format
            pv_uci = [move.to_uci() for move in result.pv]
            
            lines.append(AnalysisLine(
                score=score_pawns,
                mate=None,  # TODO: Detect mate scores
                pv=pv_uci,
                depth=result.depth,
                nodes=result.nodes
            ))
        
        return AnalysisResponse(
            fen=request.fen,
            lines=lines,
            is_check=in_check,
            is_checkmate=checkmate,
            is_stalemate=stalemate,
            legal_moves=legal_moves_uci
        )
        
    except Exception as e:
        logger.error(f"Error analyzing position: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/perft", response_model=PerftResponse)
async def calculate_perft(request: PerftRequest):
    """Calculate perft for a position."""
    try:
        # Parse FEN or use initial position
        state = GameState()
        if request.fen:
            state.from_fen(request.fen)
        else:
            from engine.state import create_initial_position
            state = create_initial_position()
            
        # Run perft
        start_time = time.perf_counter()
        
        from engine.perft import perft, perft_divide
        
        if request.depth == 1:
            # For depth 1, show move breakdown
            breakdown = perft_divide(state, 1)
            nodes = sum(breakdown.values())
            # Convert Move objects to UCI strings
            breakdown_dict = {}
            for move, count in breakdown.items():
                if hasattr(move, 'to_uci'):
                    breakdown_dict[move.to_uci()] = count
                else:
                    breakdown_dict[str(move)] = count
        else:
            nodes = perft(state, request.depth)
            breakdown_dict = None
        
        elapsed_ms = int((time.perf_counter() - start_time) * 1000)
        nps = int(nodes / (elapsed_ms / 1000)) if elapsed_ms > 0 else 0
        
        return PerftResponse(
            fen=state.to_fen(),
            depth=request.depth,
            nodes=nodes,
            time_ms=elapsed_ms,
            nps=nps,
            breakdown=breakdown_dict
        )
        
    except Exception as e:
        logger.error(f"Error calculating perft: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/evaluate/{fen}")
async def evaluate_position(fen: str):
    """Get static evaluation of a position."""
    try:
        # Parse FEN
        state = GameState()
        # Replace URL encoding
        fen = fen.replace("_", "/")
        state.from_fen(fen)
        
        # Get static evaluation
        score = evaluate(state)
        
        # Convert to pawns from white's perspective
        score_pawns = score / 100.0
        if state.side_to_move == 1:  # Black to move
            score_pawns = -score_pawns
        
        return {
            "fen": fen,
            "evaluation": score_pawns,
            "turn": "white" if state.side_to_move == 0 else "black"
        }
        
    except Exception as e:
        logger.error(f"Error evaluating position: {e}")
        raise HTTPException(status_code=400, detail=str(e))