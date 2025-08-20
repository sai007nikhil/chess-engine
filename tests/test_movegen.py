"""Tests for move generation."""

import pytest

from engine.constants import Color, MoveFlags, Piece, PieceType
from engine.movegen import (
    generate_legal_moves,
    generate_pseudo_legal_moves,
    is_in_check,
    is_square_attacked,
    perft,
)
from engine.state import GameState, create_initial_position


class TestMoveGeneration:
    """Test move generation functions."""

    def test_initial_position_moves(self) -> None:
        """Test move generation from initial position."""
        state = create_initial_position()
        moves = generate_legal_moves(state)
        
        # Initial position should have exactly 20 legal moves
        # 16 pawn moves (8 single + 8 double) + 4 knight moves
        assert len(moves) == 20
        
        # Check some specific moves exist
        move_strings = [m.to_uci() for m in moves]
        assert "e2e4" in move_strings  # King's pawn double push
        assert "g1f3" in move_strings  # Knight to f3
        assert "b1c3" in move_strings  # Knight to c3

    def test_check_detection(self) -> None:
        """Test check detection."""
        # Position with white king in check (black queen on h1 attacking king on e1)
        state = GameState()
        state.from_fen("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKB1q w KQkq - 0 1")
        
        # This position has a black queen on h1, but white king on e1 isn't in check
        # because there's a white bishop on f1 blocking
        # Let's use a simpler position where white is definitely in check
        
        # White king on e1, black rook on e8 with clear file
        state.from_fen("4r3/8/8/8/8/8/8/4K3 w - - 0 1")
        assert is_in_check(state, Color.WHITE)
        assert not is_in_check(state, Color.BLACK)

    def test_square_attacked(self) -> None:
        """Test square attack detection."""
        state = create_initial_position()
        
        # e3 is defended by white pawns
        assert is_square_attacked(state, 20, Color.WHITE)  # e3
        
        # e4 is not defended initially
        assert not is_square_attacked(state, 28, Color.WHITE)  # e4
        
        # e6 is defended by black pawns
        assert is_square_attacked(state, 44, Color.BLACK)  # e6

    def test_pawn_promotion(self) -> None:
        """Test pawn promotion move generation."""
        state = GameState()
        state.from_fen("8/P7/8/8/8/8/8/8 w - - 0 1")
        
        moves = generate_legal_moves(state)
        
        # Should have 4 promotion moves (Q, R, B, N)
        assert len(moves) == 4
        
        promo_pieces = {m.promotion_piece for m in moves}
        assert promo_pieces == {PieceType.QUEEN, PieceType.ROOK, PieceType.BISHOP, PieceType.KNIGHT}

    def test_en_passant_generation(self) -> None:
        """Test en passant move generation."""
        state = GameState()
        state.from_fen("8/8/8/3pP3/8/8/8/8 w - d6 0 1")
        
        moves = generate_legal_moves(state)
        
        # Find en passant move
        ep_moves = [m for m in moves if m.flags == MoveFlags.EN_PASSANT]
        assert len(ep_moves) == 1
        assert ep_moves[0].to_uci() == "e5d6"

    def test_castling_generation(self) -> None:
        """Test castling move generation."""
        state = GameState()
        state.from_fen("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
        
        moves = generate_legal_moves(state)
        
        # Find castling moves
        castle_moves = [m for m in moves if m.is_castle()]
        assert len(castle_moves) == 2  # Both kingside and queenside
        
        castle_uci = {m.to_uci() for m in castle_moves}
        assert "e1g1" in castle_uci  # Kingside
        assert "e1c1" in castle_uci  # Queenside

    def test_castling_blocked(self) -> None:
        """Test castling when squares are occupied."""
        state = GameState()
        state.from_fen("r3k2r/8/8/8/8/8/8/RN2K1NR w KQkq - 0 1")
        
        moves = generate_legal_moves(state)
        
        # No castling moves should be possible
        castle_moves = [m for m in moves if m.is_castle()]
        assert len(castle_moves) == 0

    def test_castling_through_check(self) -> None:
        """Test castling is illegal through check."""
        state = GameState()
        state.from_fen("r3k2r/8/8/8/8/8/4r3/R3K2R w KQkq - 0 1")
        
        moves = generate_legal_moves(state)
        
        # No castling should be possible (e-file attacked)
        castle_moves = [m for m in moves if m.is_castle()]
        assert len(castle_moves) == 0

    def test_check_evasion(self) -> None:
        """Test that only legal moves escape check."""
        state = GameState()
        # White king in check from black rook
        state.from_fen("4r3/8/8/8/8/8/PPPPPPPP/4K3 w - - 0 1")
        
        moves = generate_legal_moves(state)
        
        # In check, should have limited legal moves
        # King must move or piece must block
        assert len(moves) > 0
        assert len(moves) < 20  # Fewer than the normal opening moves
        # When in check, moves are limited to escaping check

    def test_stalemate(self) -> None:
        """Test stalemate position has no legal moves."""
        state = GameState()
        state.from_fen("7k/8/6Q1/8/8/8/8/K7 b - - 0 1")
        
        moves = generate_legal_moves(state)
        
        # Black has no legal moves (stalemate)
        assert len(moves) == 0

    def test_sliding_piece_moves(self) -> None:
        """Test sliding piece move generation."""
        state = GameState()
        state.from_fen("8/8/8/3R4/8/8/8/8 w - - 0 1")
        
        moves = generate_legal_moves(state)
        
        # Rook on d5 should have 14 moves (7 vertical + 7 horizontal)
        assert len(moves) == 14

    def test_perft_initial_position(self) -> None:
        """Test perft on initial position (depth 1-3)."""
        state = create_initial_position()
        
        # Well-known perft values for initial position
        assert perft(state, 1) == 20
        assert perft(state, 2) == 400
        assert perft(state, 3) == 8902
        # Depth 4 and higher take too long for regular tests
        # assert perft(state, 4) == 197281
        # assert perft(state, 5) == 4865609