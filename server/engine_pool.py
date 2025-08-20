"""Engine instance pool management."""

import threading
import uuid
from typing import Dict, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta

from engine.state import GameState, create_initial_position
from engine.search import search
from engine.movegen import generate_legal_moves, is_in_check, is_checkmate, is_stalemate
from engine.move import Move
from engine.make_unmake import make_move, unmake_move


@dataclass
class EngineInstance:
    """Single engine instance with game state."""
    game_id: str
    state: GameState
    moves: list[str]
    created_at: datetime
    last_accessed: datetime
    player_color: str = "white"
    engine_settings: Optional[dict] = None
    
    def is_expired(self, timeout_minutes: int = 30) -> bool:
        """Check if instance has expired."""
        return datetime.now() - self.last_accessed > timedelta(minutes=timeout_minutes)


class EnginePool:
    """Manages multiple engine instances for concurrent games."""
    
    def __init__(self, max_engines: int = 10):
        """Initialize engine pool."""
        self.max_engines = max_engines
        self.engines: Dict[str, EngineInstance] = {}
        self.lock = threading.Lock()
        
    def create_game(self, fen: Optional[str] = None, player_color: str = "white", 
                    engine_settings: Optional[dict] = None) -> str:
        """Create a new game instance."""
        with self.lock:
            # Clean up expired instances
            self._cleanup_expired()
            
            # Check if we've reached max engines
            if len(self.engines) >= self.max_engines:
                # Remove oldest instance
                oldest_id = min(self.engines.keys(), 
                              key=lambda k: self.engines[k].last_accessed)
                del self.engines[oldest_id]
            
            # Create new game
            game_id = str(uuid.uuid4())
            state = GameState()
            
            if fen:
                state.from_fen(fen)
            else:
                state = create_initial_position()
            
            self.engines[game_id] = EngineInstance(
                game_id=game_id,
                state=state,
                moves=[],
                created_at=datetime.now(),
                last_accessed=datetime.now(),
                player_color=player_color,
                engine_settings=engine_settings or {}
            )
            
            return game_id
    
    def get_game(self, game_id: str) -> Optional[EngineInstance]:
        """Get game instance by ID."""
        with self.lock:
            if game_id in self.engines:
                self.engines[game_id].last_accessed = datetime.now()
                return self.engines[game_id]
            return None
    
    def make_move(self, game_id: str, move_uci: str) -> tuple[bool, Optional[str]]:
        """
        Make a move in a game.
        
        Returns:
            (success, error_message)
        """
        instance = self.get_game(game_id)
        if not instance:
            return False, "Game not found"
        
        # Parse and validate move
        move = self._parse_move(instance.state, move_uci)
        if not move:
            return False, "Invalid move"
        
        # Make the move
        make_move(instance.state, move)
        instance.moves.append(move_uci)
        
        return True, None
    
    def get_engine_move(self, game_id: str) -> Optional[str]:
        """Get engine's best move for current position."""
        instance = self.get_game(game_id)
        if not instance:
            return None
        
        # Use engine settings (reduced defaults for faster testing)
        depth = instance.engine_settings.get('depth', 3)
        time_ms = instance.engine_settings.get('time_ms', 100)
        
        # Search for best move
        result = search(instance.state, depth=depth, time_ms=time_ms)
        
        if result.best_move:
            return result.best_move.to_uci()
        return None
    
    def get_legal_moves(self, game_id: str) -> list[str]:
        """Get all legal moves for current position."""
        instance = self.get_game(game_id)
        if not instance:
            return []
        
        moves = generate_legal_moves(instance.state)
        return [move.to_uci() for move in moves]
    
    def get_game_status(self, game_id: str) -> Dict:
        """Get current game status."""
        instance = self.get_game(game_id)
        if not instance:
            return {"error": "Game not found"}
        
        legal_moves = generate_legal_moves(instance.state)
        in_check = is_in_check(instance.state, instance.state.side_to_move)
        
        status = "in_progress"
        if not legal_moves:
            if in_check:
                status = "checkmate"
            else:
                status = "stalemate"
        elif instance.state.halfmove_clock >= 100:
            status = "draw"
        
        return {
            "fen": instance.state.to_fen(),
            "moves": instance.moves,
            "status": status,
            "in_check": in_check,
            "turn": "white" if instance.state.side_to_move == 0 else "black",
            "legal_moves": [m.to_uci() for m in legal_moves]
        }
    
    def delete_game(self, game_id: str) -> bool:
        """Delete a game instance."""
        with self.lock:
            if game_id in self.engines:
                del self.engines[game_id]
                return True
            return False
    
    def _parse_move(self, state: GameState, move_uci: str) -> Optional[Move]:
        """Parse UCI move string to Move object."""
        if len(move_uci) < 4:
            return None
        
        try:
            from_file = ord(move_uci[0]) - ord('a')
            from_rank = int(move_uci[1]) - 1
            to_file = ord(move_uci[2]) - ord('a')
            to_rank = int(move_uci[3]) - 1
            
            from_square = from_rank * 8 + from_file
            to_square = to_rank * 8 + to_file
            
            # Get promotion if present
            promotion = None
            if len(move_uci) == 5:
                from engine.constants import PieceType
                promo_map = {
                    'q': PieceType.QUEEN,
                    'r': PieceType.ROOK,
                    'b': PieceType.BISHOP,
                    'n': PieceType.KNIGHT,
                }
                promotion = promo_map.get(move_uci[4])
            
            # Find matching legal move
            legal_moves = generate_legal_moves(state)
            for move in legal_moves:
                if (move.from_square == from_square and 
                    move.to_square == to_square):
                    if promotion is None or move.promotion_piece == promotion:
                        return move
            
            return None
            
        except (ValueError, IndexError):
            return None
    
    def _cleanup_expired(self):
        """Remove expired game instances."""
        expired = [gid for gid, engine in self.engines.items() 
                  if engine.is_expired()]
        for gid in expired:
            del self.engines[gid]
    
    def cleanup(self):
        """Clean up all engine instances."""
        with self.lock:
            self.engines.clear()
    
    def is_healthy(self) -> bool:
        """Check if pool is healthy."""
        return len(self.engines) < self.max_engines
    
    def active_count(self) -> int:
        """Get number of active engines."""
        return len(self.engines)
    
    def available_count(self) -> int:
        """Get number of available engine slots."""
        return self.max_engines - len(self.engines)