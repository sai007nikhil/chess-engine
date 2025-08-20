"""UCI (Universal Chess Interface) protocol implementation."""

import sys
import threading
from typing import Optional

from engine.constants import Color
from engine.move import Move
from engine.movegen import generate_legal_moves
from engine.search import search
from engine.search.alphabeta import Searcher
from engine.search.time_manager import TimeControl
from engine.state import GameState, create_initial_position


class UCIEngine:
    """UCI protocol handler for the chess engine."""
    
    def __init__(self) -> None:
        """Initialize UCI engine."""
        self.state = create_initial_position()
        self.searcher = Searcher()
        self.searcher._uci_output = False  # Initialize UCI output flag
        self.search_thread: Optional[threading.Thread] = None
        self.stop_flag = threading.Event()
        
    def run(self) -> None:
        """Main UCI loop."""
        while True:
            try:
                line = input().strip()
                if not line:
                    continue
                    
                tokens = line.split()
                command = tokens[0] if tokens else ""
                
                if command == "uci":
                    self._handle_uci()
                elif command == "isready":
                    print("readyok")
                elif command == "ucinewgame":
                    self._handle_newgame()
                elif command == "position":
                    self._handle_position(tokens[1:])
                elif command == "go":
                    self._handle_go(tokens[1:])
                elif command == "stop":
                    self._handle_stop()
                elif command == "quit":
                    self._handle_stop()
                    break
                elif command == "d":
                    self._display_board()
                elif command == "eval":
                    self._display_eval()
                else:
                    # Unknown command - ignore
                    pass
                    
            except EOFError:
                break
            except Exception as e:
                print(f"info string Error: {e}", file=sys.stderr)
                
    def _handle_uci(self) -> None:
        """Handle UCI identification."""
        print("id name ChessEngine")
        print("id author AI Assistant")
        print("option name Hash type spin default 64 min 1 max 1024")
        print("option name Threads type spin default 1 min 1 max 128")
        print("option name Ponder type check default false")
        print("uciok")
        
    def _handle_newgame(self) -> None:
        """Handle new game command."""
        self.state = create_initial_position()
        self.searcher = Searcher()
        self.stop_flag.clear()
        
    def _handle_position(self, tokens: list[str]) -> None:
        """Handle position command."""
        if not tokens:
            return
            
        if tokens[0] == "startpos":
            self.state = create_initial_position()
            tokens = tokens[1:]
        elif tokens[0] == "fen":
            # Find where moves section starts
            moves_idx = -1
            for i, token in enumerate(tokens):
                if token == "moves":
                    moves_idx = i
                    break
                    
            if moves_idx == -1:
                # No moves, just FEN
                fen = " ".join(tokens[1:])
            else:
                # FEN followed by moves
                fen = " ".join(tokens[1:moves_idx])
                tokens = tokens[moves_idx:]
                
            self.state = GameState()
            self.state.from_fen(fen)
        else:
            return
            
        # Process moves if present
        if tokens and tokens[0] == "moves":
            for move_str in tokens[1:]:
                move = self._parse_move(move_str)
                if move:
                    from engine.make_unmake import make_move
                    make_move(self.state, move)
                    
    def _handle_go(self, tokens: list[str]) -> None:
        """Handle go command."""
        self.stop_flag.clear()
        
        # Parse time control
        tc = TimeControl()
        i = 0
        while i < len(tokens):
            if tokens[i] == "wtime" and i + 1 < len(tokens):
                tc.wtime = int(tokens[i + 1])
                i += 2
            elif tokens[i] == "btime" and i + 1 < len(tokens):
                tc.btime = int(tokens[i + 1])
                i += 2
            elif tokens[i] == "winc" and i + 1 < len(tokens):
                tc.winc = int(tokens[i + 1])
                i += 2
            elif tokens[i] == "binc" and i + 1 < len(tokens):
                tc.binc = int(tokens[i + 1])
                i += 2
            elif tokens[i] == "movestogo" and i + 1 < len(tokens):
                tc.movestogo = int(tokens[i + 1])
                i += 2
            elif tokens[i] == "depth" and i + 1 < len(tokens):
                tc.depth = int(tokens[i + 1])
                i += 2
            elif tokens[i] == "nodes" and i + 1 < len(tokens):
                tc.nodes = int(tokens[i + 1])
                i += 2
            elif tokens[i] == "movetime" and i + 1 < len(tokens):
                tc.movetime = int(tokens[i + 1])
                i += 2
            elif tokens[i] == "infinite":
                tc.infinite = True
                i += 1
            else:
                i += 1
                
        # Start search in a separate thread
        self.search_thread = threading.Thread(target=self._search, args=(tc,))
        self.search_thread.start()
        
    def _handle_stop(self) -> None:
        """Handle stop command."""
        self.stop_flag.set()
        if self.search_thread and self.search_thread.is_alive():
            self.searcher.stop_search = True
            self.search_thread.join(timeout=1.0)
            
    def _search(self, tc: TimeControl) -> None:
        """Run search in a separate thread."""
        # Enable UCI output
        original_value = getattr(self.searcher, '_uci_output', False)
        self.searcher._uci_output = True
        
        result = self.searcher.iterative_deepening(self.state, tc)
        
        # Restore original value
        self.searcher._uci_output = original_value
        
        if result.best_move:
            ponder_move = ""
            if len(result.pv) > 1:
                ponder_move = f" ponder {result.pv[1].to_uci()}"
            print(f"bestmove {result.best_move.to_uci()}{ponder_move}")
        else:
            print("bestmove 0000")
            
    def _parse_move(self, move_str: str) -> Optional[Move]:
        """Parse a move in UCI format (e.g., 'e2e4', 'e7e8q')."""
        if len(move_str) < 4:
            return None
            
        try:
            from_file = ord(move_str[0]) - ord('a')
            from_rank = int(move_str[1]) - 1
            to_file = ord(move_str[2]) - ord('a')
            to_rank = int(move_str[3]) - 1
            
            from_square = from_rank * 8 + from_file
            to_square = to_rank * 8 + to_file
            
            # Get promotion piece if present
            promotion = None
            if len(move_str) == 5:
                promo_char = move_str[4].lower()
                from engine.constants import PieceType
                promo_map = {
                    'q': PieceType.QUEEN,
                    'r': PieceType.ROOK,
                    'b': PieceType.BISHOP,
                    'n': PieceType.KNIGHT,
                }
                promotion = promo_map.get(promo_char)
                
            # Find the matching legal move
            moves = generate_legal_moves(self.state)
            for move in moves:
                if (move.from_square == from_square and 
                    move.to_square == to_square):
                    if promotion is None or move.promotion_piece == promotion:
                        return move
                        
            return None
            
        except (ValueError, IndexError):
            return None
            
    def _display_board(self) -> None:
        """Display the current board position."""
        print(self.state.to_ascii())
        print(f"FEN: {self.state.to_fen()}")
        
    def _display_eval(self) -> None:
        """Display static evaluation of current position."""
        from engine.eval import evaluate
        score = evaluate(self.state)
        
        # Flip score for black's perspective
        if self.state.side_to_move == Color.BLACK:
            score = -score
            
        print(f"info string Static eval: {score} cp")


def main() -> None:
    """Main entry point for UCI interface."""
    engine = UCIEngine()
    engine.run()


if __name__ == "__main__":
    main()