"""Command-line interface for playing chess."""

import sys
from typing import Optional

from engine.constants import Color, Piece
from engine.eval import evaluate
from engine.make_unmake import make_move, unmake_move
from engine.move import Move
from engine.movegen import generate_legal_moves, is_in_check, is_checkmate, is_stalemate
from engine.search import search
from engine.state import GameState, create_initial_position


class ChessCLI:
    """Command-line interface for playing chess."""
    
    def __init__(self) -> None:
        """Initialize the CLI."""
        self.state = create_initial_position()
        self.history: list[tuple[Move, any]] = []
        self.computer_color: Optional[Color] = None
        
    def run(self) -> None:
        """Main CLI loop."""
        self._print_welcome()
        self._setup_game()
        
        while True:
            self._display_board()
            
            # Check game over conditions
            if self._check_game_over():
                break
                
            # Computer's turn
            if self.computer_color == self.state.side_to_move:
                print("\nComputer is thinking...")
                result = search(self.state, depth=6)
                if result.best_move:
                    print(f"Computer plays: {result.best_move.to_uci()}")
                    undo = make_move(self.state, result.best_move)
                    self.history.append((result.best_move, undo))
                else:
                    print("Computer has no legal moves!")
                    break
            else:
                # Human's turn
                if not self._handle_human_move():
                    break
                    
        print("\nThanks for playing!")
        
    def _print_welcome(self) -> None:
        """Print welcome message."""
        print("\n" + "=" * 50)
        print("       CHESS ENGINE - Command Line Interface")
        print("=" * 50)
        print("\nCommands:")
        print("  Move: Enter move in UCI format (e.g., e2e4, g1f3)")
        print("  undo: Take back last move")
        print("  eval: Show position evaluation")
        print("  fen: Display FEN string")
        print("  moves: List all legal moves")
        print("  quit: Exit the game")
        print()
        
    def _setup_game(self) -> None:
        """Setup game mode."""
        while True:
            print("Choose game mode:")
            print("1. Play as White")
            print("2. Play as Black")
            print("3. Two players")
            print("4. Watch computer vs computer")
            
            choice = input("\nEnter choice (1-4): ").strip()
            
            if choice == "1":
                self.computer_color = Color.BLACK
                break
            elif choice == "2":
                self.computer_color = Color.WHITE
                break
            elif choice == "3":
                self.computer_color = None
                break
            elif choice == "4":
                self.computer_color = Color.WHITE  # Computer plays both
                print("\nComputer will play both sides. Press Ctrl+C to stop.")
                self._watch_computer_game()
                sys.exit(0)
            else:
                print("Invalid choice. Please try again.\n")
                
    def _watch_computer_game(self) -> None:
        """Watch computer play against itself."""
        move_count = 0
        try:
            while True:
                self._display_board()
                
                if self._check_game_over():
                    break
                    
                # Computer plays both sides
                print(f"\n{'White' if self.state.side_to_move == Color.WHITE else 'Black'} is thinking...")
                result = search(self.state, depth=4)  # Reduced depth for faster play
                
                if result.best_move:
                    move_count += 1
                    print(f"Move {move_count}: {result.best_move.to_uci()}")
                    undo = make_move(self.state, result.best_move)
                    self.history.append((result.best_move, undo))
                else:
                    break
                    
        except KeyboardInterrupt:
            print("\n\nGame interrupted.")
            
    def _display_board(self) -> None:
        """Display the current board."""
        print("\n" + self.state.to_ascii())
        print(f"\n{'White' if self.state.side_to_move == Color.WHITE else 'Black'} to move")
        
        # Show if in check
        if is_in_check(self.state, self.state.side_to_move):
            print("CHECK!")
            
    def _check_game_over(self) -> bool:
        """Check if game is over."""
        # Generate legal moves to check for checkmate/stalemate
        moves = generate_legal_moves(self.state)
        
        if not moves:
            if is_checkmate(self.state):
                winner = "Black" if self.state.side_to_move == Color.WHITE else "White"
                print(f"\nCHECKMATE! {winner} wins!")
            else:
                print("\nSTALEMATE! Draw!")
            return True
            
        # Check for draws
        if self.state.halfmove_clock >= 100:
            print("\nDRAW by 50-move rule!")
            return True
            
        # TODO: Check for threefold repetition
        # TODO: Check for insufficient material
        
        return False
        
    def _handle_human_move(self) -> bool:
        """Handle human player input."""
        while True:
            move_input = input(f"\n{'White' if self.state.side_to_move == Color.WHITE else 'Black'} move: ").strip().lower()
            
            if move_input == "quit":
                return False
            elif move_input == "undo":
                self._undo_move()
            elif move_input == "eval":
                self._show_evaluation()
            elif move_input == "fen":
                print(f"FEN: {self.state.to_fen()}")
            elif move_input == "moves":
                self._list_moves()
            elif move_input == "help":
                self._print_welcome()
            else:
                # Try to parse as a move
                move = self._parse_move(move_input)
                if move:
                    undo = make_move(self.state, move)
                    self.history.append((move, undo))
                    return True
                else:
                    print("Invalid move! Enter move in format: e2e4")
                    
    def _parse_move(self, move_str: str) -> Optional[Move]:
        """Parse a move string in UCI format."""
        if len(move_str) < 4:
            return None
            
        try:
            from_file = ord(move_str[0]) - ord('a')
            from_rank = int(move_str[1]) - 1
            to_file = ord(move_str[2]) - ord('a')
            to_rank = int(move_str[3]) - 1
            
            if not (0 <= from_file < 8 and 0 <= from_rank < 8 and
                    0 <= to_file < 8 and 0 <= to_rank < 8):
                return None
                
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
            
    def _undo_move(self) -> None:
        """Undo the last move."""
        if not self.history:
            print("No moves to undo!")
            return
            
        # Undo last move
        move, undo = self.history.pop()
        unmake_move(self.state, undo)
        print(f"Undid move: {move.to_uci()}")
        
        # If playing against computer, also undo computer's move
        if self.computer_color is not None and self.history:
            move, undo = self.history.pop()
            unmake_move(self.state, undo)
            print(f"Also undid: {move.to_uci()}")
            
    def _show_evaluation(self) -> None:
        """Show position evaluation."""
        score = evaluate(self.state)
        
        # Show from current player's perspective
        if self.state.side_to_move == Color.BLACK:
            score = -score
            
        if score > 0:
            print(f"Evaluation: +{score/100:.2f} (better for {'White' if self.state.side_to_move == Color.WHITE else 'Black'})")
        elif score < 0:
            print(f"Evaluation: {score/100:.2f} (better for {'Black' if self.state.side_to_move == Color.WHITE else 'White'})")
        else:
            print("Evaluation: 0.00 (equal)")
            
    def _list_moves(self) -> None:
        """List all legal moves."""
        moves = generate_legal_moves(self.state)
        if not moves:
            print("No legal moves!")
            return
            
        print(f"Legal moves ({len(moves)}):")
        move_strs = [move.to_uci() for move in moves]
        
        # Group moves by piece
        piece_moves = {}
        for move in moves:
            piece_type = self._get_piece_name(move.moving_piece)
            if piece_type not in piece_moves:
                piece_moves[piece_type] = []
            piece_moves[piece_type].append(move.to_uci())
            
        for piece_type, moves_list in sorted(piece_moves.items()):
            print(f"  {piece_type}: {', '.join(sorted(moves_list))}")
            
    def _get_piece_name(self, piece: Piece) -> str:
        """Get piece name for display."""
        from engine.constants import PieceType
        
        piece_type = PieceType(abs(piece) % 6)
        names = {
            PieceType.PAWN: "Pawns",
            PieceType.KNIGHT: "Knights",
            PieceType.BISHOP: "Bishops",
            PieceType.ROOK: "Rooks",
            PieceType.QUEEN: "Queen",
            PieceType.KING: "King",
        }
        return names.get(piece_type, "Unknown")


def main() -> None:
    """Main entry point for CLI."""
    cli = ChessCLI()
    try:
        cli.run()
    except KeyboardInterrupt:
        print("\n\nGame interrupted.")
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()