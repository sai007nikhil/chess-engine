"""Quiescence search to avoid horizon effect."""

from typing import Optional

from engine.constants import Color
from engine.eval import evaluate
from engine.make_unmake import make_move, unmake_move
from engine.move import Move
from engine.movegen import generate_legal_moves, is_in_check
from engine.state import GameState


def quiescence_search(
    state: GameState,
    alpha: int,
    beta: int,
    max_depth: int = 10,
) -> int:
    """
    Quiescence search - search only captures to avoid horizon effect.
    
    Args:
        state: Current position
        alpha: Alpha bound
        beta: Beta bound
        max_depth: Maximum quiescence depth
        
    Returns:
        Evaluation score
    """
    # Don't go too deep in quiescence
    if max_depth <= 0:
        return evaluate(state)
        
    # Stand pat - evaluate current position
    stand_pat = evaluate(state)
    
    # If we're already doing well, we can return
    if stand_pat >= beta:
        return beta
        
    # Update alpha
    if stand_pat > alpha:
        alpha = stand_pat
        
    # Generate only capture moves (and checks if in check)
    in_check = is_in_check(state, state.side_to_move)
    
    if in_check:
        # If in check, we must consider all moves
        moves = generate_legal_moves(state)
        
        # If no moves, it's checkmate or stalemate
        if not moves:
            if in_check:
                return -30000  # Checkmate
            else:
                return 0  # Stalemate
    else:
        # Only consider captures
        all_moves = generate_legal_moves(state)
        moves = [m for m in all_moves if m.is_capture() or m.is_promotion()]
        
        # Sort captures by MVV-LVA (Most Valuable Victim - Least Valuable Attacker)
        moves.sort(key=lambda m: _mvv_lva_score(m), reverse=True)
        
    # Search captures
    for move in moves:
        # Make move
        undo = make_move(state, move)
        
        # Recursive quiescence search
        score = -quiescence_search(state, -beta, -alpha, max_depth - 1)
        
        # Unmake move
        unmake_move(state, undo)
        
        # Beta cutoff
        if score >= beta:
            return beta
            
        # Update alpha
        if score > alpha:
            alpha = score
            
    return alpha


def _mvv_lva_score(move: Move) -> int:
    """Score a capture for MVV-LVA ordering."""
    from engine.constants import MATERIAL_VALUES, PieceType
    
    if not move.is_capture():
        return 0
        
    # Get piece values
    victim_type = PieceType(abs(move.captured_piece) % 6) if move.captured_piece != -1 else PieceType.PAWN
    attacker_type = PieceType(abs(move.moving_piece) % 6)
    
    victim_value = MATERIAL_VALUES.get(victim_type, 100)
    attacker_value = MATERIAL_VALUES.get(attacker_type, 100)
    
    # MVV-LVA: prioritize capturing valuable pieces with less valuable pieces
    return victim_value * 10 - attacker_value