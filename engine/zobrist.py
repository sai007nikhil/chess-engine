"""Zobrist hashing for position identification."""

import random
from typing import Final

from engine.constants import CastlingRights, Color, Piece

# Set a fixed seed for reproducibility
random.seed(0x1234567890ABCDEF)

# Zobrist keys for pieces on squares (12 piece types × 64 squares)
PIECE_KEYS: Final[list[list[int]]] = [
    [random.getrandbits(64) for _ in range(64)] for _ in range(12)
]

# Zobrist keys for side to move
SIDE_KEY: Final[int] = random.getrandbits(64)

# Zobrist keys for castling rights (16 possible states)
CASTLING_KEYS: Final[list[int]] = [random.getrandbits(64) for _ in range(16)]

# Zobrist keys for en passant file (8 files + no en passant)
EN_PASSANT_KEYS: Final[list[int]] = [random.getrandbits(64) for _ in range(9)]


def hash_piece(hash_value: int, piece: Piece, square: int) -> int:
    """Update hash for a piece on a square."""
    if piece == Piece.EMPTY:
        return hash_value
    return hash_value ^ PIECE_KEYS[piece][square]


def hash_side(hash_value: int, side: Color) -> int:
    """Update hash for side to move."""
    if side == Color.BLACK:
        return hash_value ^ SIDE_KEY
    return hash_value


def hash_castling(hash_value: int, castling_rights: int) -> int:
    """Update hash for castling rights."""
    return hash_value ^ CASTLING_KEYS[castling_rights & 0xF]


def hash_en_passant(hash_value: int, en_passant_square: int) -> int:
    """Update hash for en passant square."""
    if en_passant_square == -1:
        return hash_value ^ EN_PASSANT_KEYS[8]
    file = en_passant_square % 8
    return hash_value ^ EN_PASSANT_KEYS[file]


def compute_hash(
    pieces: list[list[int]],
    side_to_move: Color,
    castling_rights: int,
    en_passant_square: int,
) -> int:
    """Compute the complete Zobrist hash for a position."""
    hash_value = 0

    # Hash all pieces
    for piece_type in range(12):
        bitboard = pieces[piece_type]
        while bitboard:
            square = (bitboard & -bitboard).bit_length() - 1
            hash_value = hash_piece(hash_value, Piece(piece_type), square)
            bitboard &= bitboard - 1

    # Hash side to move
    hash_value = hash_side(hash_value, side_to_move)

    # Hash castling rights
    hash_value = hash_castling(hash_value, castling_rights)

    # Hash en passant
    hash_value = hash_en_passant(hash_value, en_passant_square)

    return hash_value


def update_hash_move(
    hash_value: int,
    from_square: int,
    to_square: int,
    moving_piece: Piece,
    captured_piece: Piece,
    old_castling: int,
    new_castling: int,
    old_en_passant: int,
    new_en_passant: int,
    side_to_move: Color,
) -> int:
    """Update hash after a move."""
    # Remove moving piece from source
    hash_value ^= PIECE_KEYS[moving_piece][from_square]

    # Add moving piece to destination
    hash_value ^= PIECE_KEYS[moving_piece][to_square]

    # Remove captured piece if any
    if captured_piece != Piece.EMPTY:
        hash_value ^= PIECE_KEYS[captured_piece][to_square]

    # Update castling rights
    if old_castling != new_castling:
        hash_value ^= CASTLING_KEYS[old_castling & 0xF]
        hash_value ^= CASTLING_KEYS[new_castling & 0xF]

    # Update en passant
    if old_en_passant != new_en_passant:
        if old_en_passant != -1:
            hash_value ^= EN_PASSANT_KEYS[old_en_passant % 8]
        else:
            hash_value ^= EN_PASSANT_KEYS[8]

        if new_en_passant != -1:
            hash_value ^= EN_PASSANT_KEYS[new_en_passant % 8]
        else:
            hash_value ^= EN_PASSANT_KEYS[8]

    # Switch side to move
    hash_value ^= SIDE_KEY

    return hash_value