"""Tests for bitboard utilities."""

import pytest

from engine.bitboards import (
    KING_ATTACKS,
    KNIGHT_ATTACKS,
    Rays,
    clear_bit,
    count_bits,
    get_bit,
    get_lsb,
    get_msb,
    iterate_bits,
    pop_bit,
    set_bit,
    shift_east,
    shift_north,
    shift_south,
    shift_west,
    toggle_bit,
)


class TestBitboardBasics:
    """Test basic bitboard operations."""

    def test_set_bit(self) -> None:
        """Test setting bits."""
        bb = 0
        bb = set_bit(bb, 0)  # A1
        assert bb == 1
        bb = set_bit(bb, 63)  # H8
        assert bb == (1 | (1 << 63))

    def test_clear_bit(self) -> None:
        """Test clearing bits."""
        bb = 0xFF  # First rank all set
        bb = clear_bit(bb, 0)  # Clear A1
        assert bb == 0xFE
        bb = clear_bit(bb, 7)  # Clear H1
        assert bb == 0x7E

    def test_toggle_bit(self) -> None:
        """Test toggling bits."""
        bb = 0
        bb = toggle_bit(bb, 10)
        assert get_bit(bb, 10)
        bb = toggle_bit(bb, 10)
        assert not get_bit(bb, 10)

    def test_get_bit(self) -> None:
        """Test getting bit values."""
        bb = 0x101  # A1 and A2 set
        assert get_bit(bb, 0)  # A1
        assert get_bit(bb, 8)  # A2
        assert not get_bit(bb, 1)  # B1

    def test_pop_bit(self) -> None:
        """Test popping bits."""
        bb = 0x5  # A1 and C1 set
        square, bb = pop_bit(bb)
        assert square == 0  # A1 (LSB)
        assert bb == 0x4  # Only C1 remains
        square, bb = pop_bit(bb)
        assert square == 2  # C1
        assert bb == 0
        square, bb = pop_bit(bb)
        assert square == -1  # Empty bitboard

    def test_count_bits(self) -> None:
        """Test bit counting."""
        assert count_bits(0) == 0
        assert count_bits(0xFF) == 8
        assert count_bits(0x5555555555555555) == 32

    def test_lsb_msb(self) -> None:
        """Test LSB and MSB extraction."""
        bb = 0x1001
        assert get_lsb(bb) == 0
        assert get_msb(bb) == 12
        assert get_lsb(0) == -1
        assert get_msb(0) == -1

    def test_iterate_bits(self) -> None:
        """Test bit iteration."""
        bb = 0x105  # Squares 0, 2, 8
        squares = list(iterate_bits(bb))
        assert squares == [0, 2, 8]


class TestBitboardShifts:
    """Test bitboard shift operations."""

    def test_shift_north(self) -> None:
        """Test north (up) shift."""
        bb = 0xFF  # First rank
        shifted = shift_north(bb)
        assert shifted == 0xFF00  # Second rank

    def test_shift_south(self) -> None:
        """Test south (down) shift."""
        bb = 0xFF00  # Second rank
        shifted = shift_south(bb)
        assert shifted == 0xFF  # First rank

    def test_shift_east(self) -> None:
        """Test east (right) shift."""
        bb = 0x0101010101010101  # A file
        shifted = shift_east(bb)
        assert shifted == 0x0202020202020202  # B file
        # H file should not wrap
        bb = 0x8080808080808080  # H file
        shifted = shift_east(bb)
        assert shifted == 0

    def test_shift_west(self) -> None:
        """Test west (left) shift."""
        bb = 0x0202020202020202  # B file
        shifted = shift_west(bb)
        assert shifted == 0x0101010101010101  # A file
        # A file should not wrap
        bb = 0x0101010101010101  # A file
        shifted = shift_west(bb)
        assert shifted == 0


class TestPrecomputedAttacks:
    """Test precomputed attack patterns."""

    def test_knight_attacks(self) -> None:
        """Test knight attack patterns."""
        # Knight on E4 (square 28)
        attacks = KNIGHT_ATTACKS[28]
        expected_squares = [
            11, 13,  # C3, G3
            18, 22,  # C5, G5
            34, 38,  # C4, G4
            43, 45,  # D6, F6
        ]
        for sq in expected_squares:
            assert get_bit(attacks, sq), f"Knight from E4 should attack {sq}"

    def test_king_attacks(self) -> None:
        """Test king attack patterns."""
        # King on E4 (square 28)
        attacks = KING_ATTACKS[28]
        expected_squares = [
            19, 20, 21,  # D3, E3, F3
            27, 29,      # D4, F4
            35, 36, 37,  # D5, E5, F5
        ]
        for sq in expected_squares:
            assert get_bit(attacks, sq), f"King from E4 should attack {sq}"

    def test_rays(self) -> None:
        """Test ray attacks."""
        # Test from E4 (square 28)
        assert Rays.NORTH[28] & (1 << 36)  # E5
        assert Rays.NORTH[28] & (1 << 44)  # E6
        assert Rays.SOUTH[28] & (1 << 20)  # E3
        assert Rays.SOUTH[28] & (1 << 12)  # E2
        assert Rays.EAST[28] & (1 << 29)   # F4
        assert Rays.EAST[28] & (1 << 30)   # G4
        assert Rays.WEST[28] & (1 << 27)   # D4
        assert Rays.WEST[28] & (1 << 26)   # C4