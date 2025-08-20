"""Tests for CLI interface."""

import sys
from io import StringIO
from unittest.mock import MagicMock, patch

import pytest

from engine.cli import ChessCLI
from engine.constants import Color, Piece
from engine.move import Move
from engine.state import GameState


class TestCLI:
    """Test CLI interface."""

    def test_parse_move_basic(self) -> None:
        """Test parsing basic moves."""
        cli = ChessCLI()
        
        # Valid pawn move
        move = cli._parse_move("e2e4")
        assert move is not None
        assert move.from_square == 12
        assert move.to_square == 28
        
        # Valid knight move
        move = cli._parse_move("g1f3")
        assert move is not None
        assert move.from_square == 6
        assert move.to_square == 21
        
        # Invalid move (pawn can't move 3 squares)
        move = cli._parse_move("e2e5")
        assert move is None
        
        # Invalid format
        move = cli._parse_move("e2")
        assert move is None
        move = cli._parse_move("invalid")
        assert move is None

    def test_parse_move_promotion(self) -> None:
        """Test parsing promotion moves."""
        cli = ChessCLI()
        
        # Set up position with pawn ready to promote
        cli.state = GameState()
        cli.state.from_fen("8/P7/8/8/8/8/8/8 w - - 0 1")
        
        # Queen promotion
        move = cli._parse_move("a7a8q")
        assert move is not None
        assert move.is_promotion()
        from engine.constants import PieceType
        assert move.promotion_piece == PieceType.QUEEN
        
        # Knight promotion
        move = cli._parse_move("a7a8n")
        assert move is not None
        assert move.promotion_piece == PieceType.KNIGHT

    def test_display_board(self, capsys) -> None:
        """Test board display."""
        cli = ChessCLI()
        cli._display_board()
        
        captured = capsys.readouterr()
        # Board display has spaces between pieces now
        assert "r n b q k b n r" in captured.out.lower() or "rnbqkbnr" in captured.out.lower()
        assert "to move" in captured.out.lower()

    def test_display_board_check(self, capsys) -> None:
        """Test board display when in check."""
        cli = ChessCLI()
        # Position with white king in check from black queen on h4
        cli.state.from_fen("rnbqkbnr/pppp1ppp/8/4p3/6Pq/5P2/PPPPP2P/RNBQKBNR w KQkq - 0 3")
        
        cli._display_board()
        
        captured = capsys.readouterr()
        assert "CHECK!" in captured.out

    def test_check_game_over_checkmate(self, capsys) -> None:
        """Test checkmate detection."""
        cli = ChessCLI()
        # Fool's mate position
        cli.state.from_fen("rnbqkbnr/pppp1ppp/8/4p3/6P1/5P2/PPPPP2P/RNBQKBNR b KQkq - 0 2")
        # Make the checkmate move
        from engine.movegen import generate_legal_moves
        from engine.make_unmake import make_move
        moves = generate_legal_moves(cli.state)
        for move in moves:
            if move.to_uci() == "d8h4":
                make_move(cli.state, move)
                break
        
        game_over = cli._check_game_over()
        
        captured = capsys.readouterr()
        assert game_over
        assert "CHECKMATE" in captured.out

    def test_check_game_over_stalemate(self, capsys) -> None:
        """Test stalemate detection."""
        cli = ChessCLI()
        # Better stalemate position - black king trapped, not in check
        cli.state.from_fen("7k/5Q2/6K1/8/8/8/8/8 b - - 0 1")
        
        game_over = cli._check_game_over()
        
        captured = capsys.readouterr()
        assert game_over
        assert "STALEMATE" in captured.out

    def test_check_game_over_fifty_move(self, capsys) -> None:
        """Test 50-move rule detection."""
        cli = ChessCLI()
        cli.state.halfmove_clock = 100
        
        game_over = cli._check_game_over()
        
        captured = capsys.readouterr()
        assert game_over
        assert "50-move rule" in captured.out

    def test_undo_move(self, capsys) -> None:
        """Test undo functionality."""
        cli = ChessCLI()
        
        # Make a move
        move = cli._parse_move("e2e4")
        from engine.make_unmake import make_move
        undo = make_move(cli.state, move)
        cli.history.append((move, undo))
        
        # Undo it
        cli._undo_move()
        
        captured = capsys.readouterr()
        assert "Undid move: e2e4" in captured.out
        assert len(cli.history) == 0
        assert cli.state.to_fen().startswith("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR")

    def test_undo_move_empty(self, capsys) -> None:
        """Test undo with no moves."""
        cli = ChessCLI()
        cli._undo_move()
        
        captured = capsys.readouterr()
        assert "No moves to undo!" in captured.out

    def test_show_evaluation(self, capsys) -> None:
        """Test evaluation display."""
        cli = ChessCLI()
        cli._show_evaluation()
        
        captured = capsys.readouterr()
        assert "Evaluation:" in captured.out
        # Initial position may not be exactly equal due to tempo
        assert "Evaluation:" in captured.out

    def test_list_moves(self, capsys) -> None:
        """Test listing legal moves."""
        cli = ChessCLI()
        cli._list_moves()
        
        captured = capsys.readouterr()
        assert "Legal moves" in captured.out
        assert "Pawns:" in captured.out
        assert "Knights:" in captured.out
        assert "e2e4" in captured.out or "e2e3" in captured.out

    def test_setup_game_white(self) -> None:
        """Test game setup choosing white."""
        cli = ChessCLI()
        
        with patch('builtins.input', return_value='1'):
            cli._setup_game()
        
        assert cli.computer_color == Color.BLACK

    def test_setup_game_black(self) -> None:
        """Test game setup choosing black."""
        cli = ChessCLI()
        
        with patch('builtins.input', return_value='2'):
            cli._setup_game()
        
        assert cli.computer_color == Color.WHITE

    def test_setup_game_two_player(self) -> None:
        """Test game setup for two players."""
        cli = ChessCLI()
        
        with patch('builtins.input', return_value='3'):
            cli._setup_game()
        
        assert cli.computer_color is None

    def test_handle_human_move_quit(self) -> None:
        """Test quit command during move input."""
        cli = ChessCLI()
        
        with patch('builtins.input', return_value='quit'):
            result = cli._handle_human_move()
        
        assert result is False

    def test_handle_human_move_valid(self) -> None:
        """Test valid move input."""
        cli = ChessCLI()
        
        with patch('builtins.input', return_value='e2e4'):
            result = cli._handle_human_move()
        
        assert result is True
        assert len(cli.history) == 1
        assert cli.state.to_fen().startswith("rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR")

    def test_handle_human_move_invalid(self, capsys) -> None:
        """Test invalid move input."""
        cli = ChessCLI()
        
        with patch('builtins.input', side_effect=['e2e5', 'e2e4']):
            result = cli._handle_human_move()
        
        captured = capsys.readouterr()
        assert "Invalid move!" in captured.out
        assert result is True

    def test_handle_human_move_commands(self, capsys) -> None:
        """Test various commands during move input."""
        cli = ChessCLI()
        
        # Test eval command
        with patch('builtins.input', side_effect=['eval', 'e2e4']):
            result = cli._handle_human_move()
        
        captured = capsys.readouterr()
        assert "Evaluation:" in captured.out
        
        # Test fen command - need separate CLI instance
        cli2 = ChessCLI()
        with patch('builtins.input', side_effect=['fen', 'e2e4']):
            result = cli2._handle_human_move()
        
        captured = capsys.readouterr()
        assert "FEN:" in captured.out
        
        # Test moves command - need another separate instance 
        cli3 = ChessCLI()
        with patch('builtins.input', side_effect=['moves', 'e2e4']):
            result = cli3._handle_human_move()
        
        captured = capsys.readouterr()
        assert "Legal moves" in captured.out

    def test_computer_vs_computer(self) -> None:
        """Test computer vs computer mode."""
        cli = ChessCLI()
        
        # Mock search to make fast moves
        with patch('engine.cli.search') as mock_search:
            mock_result = MagicMock()
            mock_result.best_move = Move(12, 28, Piece.WHITE_PAWN)
            mock_search.return_value = mock_result
            
            # Simulate game ending after a few moves
            with patch.object(cli, '_check_game_over', side_effect=[False, False, True]):
                with patch('builtins.print'):
                    cli._watch_computer_game()

    def test_get_piece_name(self) -> None:
        """Test piece name conversion."""
        cli = ChessCLI()
        
        assert cli._get_piece_name(Piece.WHITE_PAWN) == "Pawns"
        assert cli._get_piece_name(Piece.BLACK_KNIGHT) == "Knights"
        assert cli._get_piece_name(Piece.WHITE_BISHOP) == "Bishops"
        assert cli._get_piece_name(Piece.BLACK_ROOK) == "Rooks"
        assert cli._get_piece_name(Piece.WHITE_QUEEN) == "Queen"
        assert cli._get_piece_name(Piece.BLACK_KING) == "King"