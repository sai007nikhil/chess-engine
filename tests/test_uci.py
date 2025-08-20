"""Tests for UCI protocol implementation."""

import io
import sys
import threading
import time
from unittest.mock import MagicMock, patch

import pytest

from engine.state import create_initial_position
from engine.uci import UCIEngine


class TestUCIProtocol:
    """Test UCI protocol implementation."""

    def test_uci_identification(self, capsys) -> None:
        """Test UCI identification command."""
        engine = UCIEngine()
        engine._handle_uci()
        
        captured = capsys.readouterr()
        assert "id name ChessEngine" in captured.out
        assert "id author" in captured.out
        assert "uciok" in captured.out

    def test_isready_command(self, capsys) -> None:
        """Test isready command."""
        engine = UCIEngine()
        
        with patch('builtins.input', side_effect=["isready", "quit"]):
            engine.run()
                
        captured = capsys.readouterr()
        assert "readyok" in captured.out

    def test_position_startpos(self) -> None:
        """Test position startpos command."""
        engine = UCIEngine()
        engine._handle_position(["startpos"])
        
        # Should be at initial position
        assert engine.state.to_fen().startswith("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq")

    def test_position_fen(self) -> None:
        """Test position fen command."""
        engine = UCIEngine()
        fen = "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 0 3"
        engine._handle_position(["fen"] + fen.split())
        
        assert engine.state.to_fen().startswith("r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R")

    def test_position_with_moves(self) -> None:
        """Test position command with moves."""
        engine = UCIEngine()
        engine._handle_position(["startpos", "moves", "e2e4", "e7e5"])
        
        # After e4 e5
        assert engine.state.to_fen().startswith("rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR")

    def test_go_fixed_depth(self) -> None:
        """Test go command with fixed depth."""
        engine = UCIEngine()
        engine._handle_position(["startpos"])
        
        # Mock the search to avoid long running time
        with patch.object(engine.searcher, 'iterative_deepening') as mock_search:
            from engine.move import Move
            from engine.constants import Piece
            
            mock_result = MagicMock()
            mock_result.best_move = Move(12, 28, Piece.WHITE_PAWN)  # e2e4
            mock_result.pv = [mock_result.best_move]
            mock_search.return_value = mock_result
            
            engine._handle_go(["depth", "1"])
            
            # Wait for search thread to finish
            if engine.search_thread:
                engine.search_thread.join(timeout=1.0)
            
            # Verify search was called
            assert mock_search.called

    def test_go_movetime(self) -> None:
        """Test go command with fixed move time."""
        engine = UCIEngine()
        engine._handle_position(["startpos"])
        
        with patch.object(engine.searcher, 'iterative_deepening') as mock_search:
            from engine.move import Move
            from engine.constants import Piece
            
            mock_result = MagicMock()
            mock_result.best_move = Move(12, 28, Piece.WHITE_PAWN)
            mock_result.pv = [mock_result.best_move]
            mock_search.return_value = mock_result
            
            engine._handle_go(["movetime", "100"])
            
            if engine.search_thread:
                engine.search_thread.join(timeout=1.0)
            
            # Check that time control was set correctly
            call_args = mock_search.call_args
            tc = call_args[0][1]  # Second argument is TimeControl
            assert tc.movetime == 100

    def test_go_tournament_time(self) -> None:
        """Test go command with tournament time control."""
        engine = UCIEngine()
        engine._handle_position(["startpos"])
        
        with patch.object(engine.searcher, 'iterative_deepening') as mock_search:
            from engine.move import Move
            from engine.constants import Piece
            
            mock_result = MagicMock()
            mock_result.best_move = Move(12, 28, Piece.WHITE_PAWN)
            mock_result.pv = [mock_result.best_move]
            mock_search.return_value = mock_result
            
            engine._handle_go(["wtime", "60000", "btime", "60000", "winc", "1000", "binc", "1000"])
            
            if engine.search_thread:
                engine.search_thread.join(timeout=1.0)
            
            # Check time control parameters
            call_args = mock_search.call_args
            tc = call_args[0][1]
            assert tc.wtime == 60000
            assert tc.btime == 60000
            assert tc.winc == 1000
            assert tc.binc == 1000

    def test_stop_command(self) -> None:
        """Test stop command."""
        engine = UCIEngine()
        engine._handle_position(["startpos"])
        
        # Start a search
        with patch.object(engine.searcher, 'iterative_deepening') as mock_search:
            # Make search take some time
            def slow_search(*args, **kwargs):
                time.sleep(0.5)
                from engine.move import Move
                from engine.constants import Piece
                mock_result = MagicMock()
                mock_result.best_move = Move(12, 28, Piece.WHITE_PAWN)
                mock_result.pv = [mock_result.best_move]
                return mock_result
                
            mock_search.side_effect = slow_search
            
            engine._handle_go(["infinite"])
            
            # Give search time to start
            time.sleep(0.1)
            
            # Stop the search
            engine._handle_stop()
            
            # Verify stop flag was set
            assert engine.stop_flag.is_set()
            assert engine.searcher.stop_search

    def test_parse_move(self) -> None:
        """Test move parsing."""
        engine = UCIEngine()
        engine._handle_position(["startpos"])
        
        # Parse e2e4
        move = engine._parse_move("e2e4")
        assert move is not None
        assert move.from_square == 12  # e2
        assert move.to_square == 28    # e4
        
        # Parse knight move
        move = engine._parse_move("g1f3")
        assert move is not None
        assert move.from_square == 6   # g1
        assert move.to_square == 21    # f3
        
        # Invalid move
        move = engine._parse_move("e2e5")  # Pawn can't move 3 squares
        assert move is None
        
        # Promotion
        engine._handle_position(["fen", "8/P7/8/8/8/8/8/8 w - - 0 1"])
        move = engine._parse_move("a7a8q")
        assert move is not None
        assert move.is_promotion()
        from engine.constants import PieceType
        assert move.promotion_piece == PieceType.QUEEN

    def test_display_board(self, capsys) -> None:
        """Test board display command."""
        engine = UCIEngine()
        engine._display_board()
        
        captured = capsys.readouterr()
        assert "rnbqkbnr" in captured.out.lower()
        assert "FEN:" in captured.out

    def test_display_eval(self, capsys) -> None:
        """Test evaluation display command."""
        engine = UCIEngine()
        engine._display_eval()
        
        captured = capsys.readouterr()
        assert "Static eval:" in captured.out
        assert "cp" in captured.out

    def test_newgame_command(self) -> None:
        """Test ucinewgame command."""
        engine = UCIEngine()
        
        # Make a move
        engine._handle_position(["startpos", "moves", "e2e4"])
        
        # New game should reset position
        engine._handle_newgame()
        
        assert engine.state.to_fen().startswith("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR")

    def test_quit_command(self) -> None:
        """Test quit command exits the loop."""
        engine = UCIEngine()
        
        with patch('builtins.input', side_effect=["quit"]):
            engine.run()  # Should exit normally
            
        # If we get here, quit worked
        assert True

    def test_bestmove_output(self, capsys) -> None:
        """Test bestmove output format."""
        engine = UCIEngine()
        engine._handle_position(["startpos"])
        
        # Mock search result
        from engine.move import Move
        from engine.constants import Piece
        from engine.search.alphabeta import SearchResult
        
        result = SearchResult(
            best_move=Move(12, 28, Piece.WHITE_PAWN),  # e2e4
            score=50,
            depth=5,
            nodes=1000,
            time_ms=100,
            pv=[Move(12, 28, Piece.WHITE_PAWN), Move(52, 36, Piece.BLACK_PAWN)]  # e2e4 e7e5
        )
        
        with patch.object(engine.searcher, 'iterative_deepening', return_value=result):
            from engine.search.time_manager import TimeControl
            engine._search(TimeControl(depth=1))
            
        captured = capsys.readouterr()
        assert "bestmove e2e4" in captured.out
        assert "ponder e7e5" in captured.out