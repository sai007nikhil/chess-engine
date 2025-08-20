"""Tests for game state representation."""

import pytest

from engine.constants import CastlingRights, Color, Piece, Square
from engine.state import GameState, create_initial_position


class TestGameState:
    """Test game state functionality."""

    def test_initial_position(self) -> None:
        """Test creating initial position."""
        state = create_initial_position()
        
        # Check some key pieces
        assert state.get_piece_at(Square.E1) == Piece.WHITE_KING
        assert state.get_piece_at(Square.D1) == Piece.WHITE_QUEEN
        assert state.get_piece_at(Square.E8) == Piece.BLACK_KING
        assert state.get_piece_at(Square.D8) == Piece.BLACK_QUEEN
        
        # Check pawns
        for file in range(8):
            assert state.get_piece_at(8 + file) == Piece.WHITE_PAWN  # Second rank
            assert state.get_piece_at(48 + file) == Piece.BLACK_PAWN  # Seventh rank
        
        # Check game state
        assert state.side_to_move == Color.WHITE
        assert state.castling_rights == CastlingRights.ALL
        assert state.en_passant_square == -1
        assert state.halfmove_clock == 0
        assert state.fullmove_number == 1

    def test_fen_parsing(self) -> None:
        """Test FEN string parsing."""
        # Test various positions
        test_positions = [
            # Initial position
            "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
            # After 1.e4
            "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1",
            # Middle game position
            "r1bqk2r/pp2npbp/2np2p1/8/2BPP3/2N2N2/PP3PPP/R1BQK2R w KQkq - 0 9",
            # Endgame position
            "8/8/4k3/8/8/4K3/4P3/8 w - - 0 1",
        ]
        
        for fen in test_positions:
            state = GameState()
            state.from_fen(fen)
            result_fen = state.to_fen()
            assert result_fen == fen, f"FEN round-trip failed: {fen} != {result_fen}"

    def test_fen_with_en_passant(self) -> None:
        """Test FEN with en passant square."""
        fen = "rnbqkbnr/ppp1pppp/8/3pP3/8/8/PPPP1PPP/RNBQKBNR w KQkq d6 0 3"
        state = GameState()
        state.from_fen(fen)
        
        assert state.en_passant_square == 43  # d6
        assert state.to_fen() == fen

    def test_fen_with_no_castling(self) -> None:
        """Test FEN with no castling rights."""
        fen = "r3k2r/8/8/8/8/8/8/R3K2R w - - 0 1"
        state = GameState()
        state.from_fen(fen)
        
        assert state.castling_rights == 0
        assert state.to_fen() == fen

    def test_fen_with_partial_castling(self) -> None:
        """Test FEN with partial castling rights."""
        fen = "r3k2r/8/8/8/8/8/8/R3K2R w Kq - 0 1"
        state = GameState()
        state.from_fen(fen)
        
        assert state.castling_rights == (CastlingRights.WHITE_KINGSIDE | CastlingRights.BLACK_QUEENSIDE)
        assert state.to_fen() == fen

    def test_set_and_clear_pieces(self) -> None:
        """Test setting and clearing pieces."""
        state = GameState()
        
        # Set a white knight on E4
        state.set_piece_at(28, Piece.WHITE_KNIGHT)
        assert state.get_piece_at(28) == Piece.WHITE_KNIGHT
        assert state.white_pieces & (1 << 28)
        
        # Clear the square
        state.clear_square(28)
        assert state.get_piece_at(28) == Piece.EMPTY
        assert not (state.white_pieces & (1 << 28))
        
        # Set a black queen on D5
        state.set_piece_at(35, Piece.BLACK_QUEEN)
        assert state.get_piece_at(35) == Piece.BLACK_QUEEN
        assert state.black_pieces & (1 << 35)

    def test_copy_state(self) -> None:
        """Test copying game state."""
        state1 = create_initial_position()
        state2 = state1.copy()
        
        # Modify state2
        state2.set_piece_at(28, Piece.WHITE_KNIGHT)
        state2.side_to_move = Color.BLACK
        
        # Ensure state1 is unchanged
        assert state1.get_piece_at(28) == Piece.EMPTY
        assert state1.side_to_move == Color.WHITE
        
        # Ensure state2 has changes
        assert state2.get_piece_at(28) == Piece.WHITE_KNIGHT
        assert state2.side_to_move == Color.BLACK

    def test_hash_consistency(self) -> None:
        """Test that hash is consistent for same position."""
        state1 = create_initial_position()
        state2 = create_initial_position()
        
        assert state1.hash_value == state2.hash_value
        
        # Make the same change to both
        state1.set_piece_at(28, Piece.WHITE_KNIGHT)
        state1.hash_value = state1._compute_hash()
        
        state2.set_piece_at(28, Piece.WHITE_KNIGHT)
        state2.hash_value = state2._compute_hash()
        
        assert state1.hash_value == state2.hash_value

    def test_invalid_fen(self) -> None:
        """Test handling of invalid FEN strings."""
        state = GameState()
        
        # Too few parts
        with pytest.raises(ValueError):
            state.from_fen("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR")
        
        # Invalid characters should be ignored (no error)
        state.from_fen("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
        assert state.to_fen() == "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"