"""Move ordering for alpha-beta search."""

from typing import Optional

from engine.constants import MATERIAL_VALUES, Piece, PieceType
from engine.move import Move


class MoveOrderer:
    """Handles move ordering for better alpha-beta pruning."""
    
    def __init__(self) -> None:
        """Initialize move orderer."""
        # Killer moves (2 per ply, up to 64 plies)
        self.killer_moves: list[list[Optional[int]]] = [[None, None] for _ in range(64)]
        
        # History heuristic (from_square x to_square)
        self.history: list[list[int]] = [[0] * 64 for _ in range(64)]
        
        # Counter moves (last_move -> counter_move)
        self.counter_moves: dict[int, int] = {}
        
    def clear(self) -> None:
        """Clear move ordering tables."""
        self.killer_moves = [[None, None] for _ in range(64)]
        self.history = [[0] * 64 for _ in range(64)]
        self.counter_moves = {}
        
    def score_move(
        self,
        move: Move,
        ply: int,
        tt_move: Optional[int] = None,
        last_move: Optional[int] = None,
    ) -> int:
        """Score a move for ordering."""
        score = 0
        move_encoded = move.encode()
        
        # TT move gets highest priority
        if tt_move and move_encoded == tt_move:
            return 1000000
            
        # Good captures (MVV-LVA)
        if move.is_capture():
            # Most Valuable Victim - Least Valuable Attacker
            victim_value = self._get_piece_value(move.captured_piece)
            attacker_value = self._get_piece_value(move.moving_piece)
            score = 100000 + victim_value * 10 - attacker_value
            
        # Killer moves
        elif ply < 64:
            if move_encoded == self.killer_moves[ply][0]:
                score = 90000
            elif move_encoded == self.killer_moves[ply][1]:
                score = 89000
                
        # Counter move
        if last_move and last_move in self.counter_moves:
            if move_encoded == self.counter_moves[last_move]:
                score = max(score, 80000)
                
        # History heuristic
        if score < 80000:  # Only for quiet moves
            score += self.history[move.from_square][move.to_square]
            
        # Promotions
        if move.is_promotion():
            if move.promotion_piece == PieceType.QUEEN:
                score += 50000
            else:
                score += 40000  # Under-promotions
                
        return score
        
    def update_killer(self, move: int, ply: int) -> None:
        """Update killer moves."""
        if ply >= 64:
            return
            
        # Don't store captures as killers
        move_obj = Move.decode(move)
        if move_obj.is_capture():
            return
            
        # Shift killer moves if not already present
        if move != self.killer_moves[ply][0]:
            self.killer_moves[ply][1] = self.killer_moves[ply][0]
            self.killer_moves[ply][0] = move
            
    def update_history(self, move: Move, depth: int, is_beta_cutoff: bool) -> None:
        """Update history heuristic."""
        if move.is_capture():
            return
            
        # Increase or decrease history score based on whether move caused cutoff
        bonus = depth * depth
        if is_beta_cutoff:
            self.history[move.from_square][move.to_square] += bonus
            # Cap at maximum value to prevent overflow
            if self.history[move.from_square][move.to_square] > 100000:
                self.history[move.from_square][move.to_square] = 100000
        else:
            self.history[move.from_square][move.to_square] -= bonus
            # Don't go too negative
            if self.history[move.from_square][move.to_square] < -100000:
                self.history[move.from_square][move.to_square] = -100000
                
    def update_counter(self, last_move: int, counter_move: int) -> None:
        """Update counter move."""
        self.counter_moves[last_move] = counter_move
        
    def age_history(self) -> None:
        """Age history scores (reduce them over time)."""
        for i in range(64):
            for j in range(64):
                self.history[i][j] //= 2
                
    def order_moves(
        self,
        moves: list[Move],
        ply: int,
        tt_move: Optional[int] = None,
        last_move: Optional[int] = None,
    ) -> list[Move]:
        """Order moves for better alpha-beta pruning."""
        # Score and sort moves
        scored_moves = [
            (self.score_move(move, ply, tt_move, last_move), move)
            for move in moves
        ]
        scored_moves.sort(reverse=True, key=lambda x: x[0])
        
        return [move for _, move in scored_moves]
        
    def _get_piece_value(self, piece: Piece) -> int:
        """Get material value of a piece."""
        if piece == Piece.EMPTY:
            return 0
            
        piece_type = PieceType(abs(piece) % 6)
        return MATERIAL_VALUES.get(piece_type, 0)