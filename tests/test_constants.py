"""Tests for engine constants."""

import pytest
from engine.constants import (
    Color,
    Piece,
    PieceType,
    Square,
    algebraic_to_square,
    coords_to_square,
    square_to_algebraic,
    square_to_coords,
)


class TestConstants:
    """Test chess constants and utility functions."""

    def test_color_values(self) -> None:
        """Test color enum values."""
        assert Color.WHITE == 0
        assert Color.BLACK == 1

    def test_piece_type_values(self) -> None:
        """Test piece type enum values."""
        assert PieceType.PAWN == 0
        assert PieceType.KNIGHT == 1
        assert PieceType.BISHOP == 2
        assert PieceType.ROOK == 3
        assert PieceType.QUEEN == 4
        assert PieceType.KING == 5

    def test_square_conversions(self) -> None:
        """Test square coordinate conversions."""
        # Test A1 (bottom-left)
        assert square_to_coords(Square.A1) == (0, 0)
        assert coords_to_square(0, 0) == Square.A1
        assert square_to_algebraic(Square.A1) == "a1"
        assert algebraic_to_square("a1") == Square.A1

        # Test H8 (top-right)
        assert square_to_coords(Square.H8) == (7, 7)
        assert coords_to_square(7, 7) == Square.H8
        assert square_to_algebraic(Square.H8) == "h8"
        assert algebraic_to_square("h8") == Square.H8

        # Test E4 (center)
        e4 = coords_to_square(4, 3)
        assert square_to_coords(e4) == (4, 3)
        assert square_to_algebraic(e4) == "e4"
        assert algebraic_to_square("e4") == e4

    def test_invalid_algebraic_notation(self) -> None:
        """Test invalid algebraic notation raises errors."""
        with pytest.raises(ValueError):
            algebraic_to_square("i1")  # Invalid file
        with pytest.raises(ValueError):
            algebraic_to_square("a9")  # Invalid rank
        with pytest.raises(ValueError):
            algebraic_to_square("a")  # Too short
        with pytest.raises(ValueError):
            algebraic_to_square("abc")  # Too long

    def test_bitboard_masks(self) -> None:
        """Test bitboard mask constants."""
        from engine.constants import FILE_A_BB, FILE_H_BB, RANK_1_BB, RANK_8_BB

        # FILE_A should have bits set on the a-file
        assert FILE_A_BB == 0x0101010101010101
        
        # FILE_H should have bits set on the h-file
        assert FILE_H_BB == 0x8080808080808080
        
        # RANK_1 should have bits set on the first rank
        assert RANK_1_BB == 0xFF
        
        # RANK_8 should have bits set on the eighth rank
        assert RANK_8_BB == 0xFF00000000000000