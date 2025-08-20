"""Bitboard utilities for chess engine."""

from typing import Iterator


def set_bit(bitboard: int, square: int) -> int:
    """Set a bit at the given square."""
    return bitboard | (1 << square)


def clear_bit(bitboard: int, square: int) -> int:
    """Clear a bit at the given square."""
    return bitboard & ~(1 << square)


def toggle_bit(bitboard: int, square: int) -> int:
    """Toggle a bit at the given square."""
    return bitboard ^ (1 << square)


def get_bit(bitboard: int, square: int) -> bool:
    """Check if a bit is set at the given square."""
    return bool(bitboard & (1 << square))


def pop_bit(bitboard: int) -> tuple[int, int]:
    """Remove and return the least significant bit index."""
    if bitboard == 0:
        return -1, 0
    square = (bitboard & -bitboard).bit_length() - 1
    return square, bitboard & (bitboard - 1)


def count_bits(bitboard: int) -> int:
    """Count the number of set bits (population count)."""
    return bin(bitboard).count('1')


def get_lsb(bitboard: int) -> int:
    """Get the index of the least significant bit."""
    if bitboard == 0:
        return -1
    return (bitboard & -bitboard).bit_length() - 1


def get_msb(bitboard: int) -> int:
    """Get the index of the most significant bit."""
    if bitboard == 0:
        return -1
    return bitboard.bit_length() - 1


def iterate_bits(bitboard: int) -> Iterator[int]:
    """Iterate over all set bit indices."""
    while bitboard:
        square = get_lsb(bitboard)
        yield square
        bitboard = clear_bit(bitboard, square)


def shift_north(bitboard: int) -> int:
    """Shift bitboard one rank up (north)."""
    return (bitboard << 8) & 0xFFFFFFFFFFFFFFFF


def shift_south(bitboard: int) -> int:
    """Shift bitboard one rank down (south)."""
    return bitboard >> 8


def shift_east(bitboard: int) -> int:
    """Shift bitboard one file right (east)."""
    return (bitboard << 1) & 0xFEFEFEFEFEFEFEFE


def shift_west(bitboard: int) -> int:
    """Shift bitboard one file left (west)."""
    return (bitboard >> 1) & 0x7F7F7F7F7F7F7F7F


def shift_north_east(bitboard: int) -> int:
    """Shift bitboard diagonally (north-east)."""
    return (bitboard << 9) & 0xFEFEFEFEFEFEFEFE


def shift_north_west(bitboard: int) -> int:
    """Shift bitboard diagonally (north-west)."""
    return (bitboard << 7) & 0x7F7F7F7F7F7F7F7F


def shift_south_east(bitboard: int) -> int:
    """Shift bitboard diagonally (south-east)."""
    return (bitboard >> 7) & 0xFEFEFEFEFEFEFEFE


def shift_south_west(bitboard: int) -> int:
    """Shift bitboard diagonally (south-west)."""
    return (bitboard >> 9) & 0x7F7F7F7F7F7F7F7F


def print_bitboard(bitboard: int) -> str:
    """Print a bitboard in a human-readable format."""
    result = []
    for rank in range(7, -1, -1):
        row = []
        for file in range(8):
            square = rank * 8 + file
            if get_bit(bitboard, square):
                row.append('1')
            else:
                row.append('.')
        result.append(' '.join(row))
    return '\n'.join(result)


# Precomputed ray attacks for sliding pieces
class Rays:
    """Precomputed ray attacks for sliding pieces."""

    NORTH: list[int] = [0] * 64
    SOUTH: list[int] = [0] * 64
    EAST: list[int] = [0] * 64
    WEST: list[int] = [0] * 64
    NORTH_EAST: list[int] = [0] * 64
    NORTH_WEST: list[int] = [0] * 64
    SOUTH_EAST: list[int] = [0] * 64
    SOUTH_WEST: list[int] = [0] * 64

    @classmethod
    def initialize(cls) -> None:
        """Initialize ray attack bitboards."""
        for square in range(64):
            rank = square // 8
            file = square % 8

            # North ray
            ray = 0
            for r in range(rank + 1, 8):
                ray |= 1 << (r * 8 + file)
            cls.NORTH[square] = ray

            # South ray
            ray = 0
            for r in range(rank - 1, -1, -1):
                ray |= 1 << (r * 8 + file)
            cls.SOUTH[square] = ray

            # East ray
            ray = 0
            for f in range(file + 1, 8):
                ray |= 1 << (rank * 8 + f)
            cls.EAST[square] = ray

            # West ray
            ray = 0
            for f in range(file - 1, -1, -1):
                ray |= 1 << (rank * 8 + f)
            cls.WEST[square] = ray

            # North-East ray
            ray = 0
            r, f = rank + 1, file + 1
            while r < 8 and f < 8:
                ray |= 1 << (r * 8 + f)
                r += 1
                f += 1
            cls.NORTH_EAST[square] = ray

            # North-West ray
            ray = 0
            r, f = rank + 1, file - 1
            while r < 8 and f >= 0:
                ray |= 1 << (r * 8 + f)
                r += 1
                f -= 1
            cls.NORTH_WEST[square] = ray

            # South-East ray
            ray = 0
            r, f = rank - 1, file + 1
            while r >= 0 and f < 8:
                ray |= 1 << (r * 8 + f)
                r -= 1
                f += 1
            cls.SOUTH_EAST[square] = ray

            # South-West ray
            ray = 0
            r, f = rank - 1, file - 1
            while r >= 0 and f >= 0:
                ray |= 1 << (r * 8 + f)
                r -= 1
                f -= 1
            cls.SOUTH_WEST[square] = ray


# Initialize rays on module load
Rays.initialize()


# Knight and King move patterns
KNIGHT_ATTACKS: list[int] = [0] * 64
KING_ATTACKS: list[int] = [0] * 64


def _init_knight_attacks() -> None:
    """Initialize knight attack patterns."""
    for square in range(64):
        rank = square // 8
        file = square % 8
        attacks = 0

        # All 8 possible knight moves
        knight_moves = [
            (rank + 2, file + 1), (rank + 2, file - 1),
            (rank - 2, file + 1), (rank - 2, file - 1),
            (rank + 1, file + 2), (rank + 1, file - 2),
            (rank - 1, file + 2), (rank - 1, file - 2),
        ]

        for r, f in knight_moves:
            if 0 <= r < 8 and 0 <= f < 8:
                attacks |= 1 << (r * 8 + f)

        KNIGHT_ATTACKS[square] = attacks


def _init_king_attacks() -> None:
    """Initialize king attack patterns."""
    for square in range(64):
        rank = square // 8
        file = square % 8
        attacks = 0

        # All 8 possible king moves
        for dr in [-1, 0, 1]:
            for df in [-1, 0, 1]:
                if dr == 0 and df == 0:
                    continue
                r = rank + dr
                f = file + df
                if 0 <= r < 8 and 0 <= f < 8:
                    attacks |= 1 << (r * 8 + f)

        KING_ATTACKS[square] = attacks


# Initialize attack patterns
_init_knight_attacks()
_init_king_attacks()