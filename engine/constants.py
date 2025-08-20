"""Chess engine constants and definitions."""

from enum import IntEnum
from typing import Final

# Board dimensions
BOARD_SIZE: Final[int] = 8
NUM_SQUARES: Final[int] = 64

# Colors
class Color(IntEnum):
    WHITE = 0
    BLACK = 1

# Piece types
class PieceType(IntEnum):
    PAWN = 0
    KNIGHT = 1
    BISHOP = 2
    ROOK = 3
    QUEEN = 4
    KING = 5

# Pieces (color + piece type encoding)
class Piece(IntEnum):
    EMPTY = -1
    WHITE_PAWN = 0
    WHITE_KNIGHT = 1
    WHITE_BISHOP = 2
    WHITE_ROOK = 3
    WHITE_QUEEN = 4
    WHITE_KING = 5
    BLACK_PAWN = 6
    BLACK_KNIGHT = 7
    BLACK_BISHOP = 8
    BLACK_ROOK = 9
    BLACK_QUEEN = 10
    BLACK_KING = 11

# Files (columns)
class File(IntEnum):
    FILE_A = 0
    FILE_B = 1
    FILE_C = 2
    FILE_D = 3
    FILE_E = 4
    FILE_F = 5
    FILE_G = 6
    FILE_H = 7

# Ranks (rows)
class Rank(IntEnum):
    RANK_1 = 0
    RANK_2 = 1
    RANK_3 = 2
    RANK_4 = 3
    RANK_5 = 4
    RANK_6 = 5
    RANK_7 = 6
    RANK_8 = 7

# Squares (0-63, A1=0, H8=63)
class Square(IntEnum):
    A1 = 0
    B1 = 1
    C1 = 2
    D1 = 3
    E1 = 4
    F1 = 5
    G1 = 6
    H1 = 7
    A2 = 8
    B2 = 9
    C2 = 10
    D2 = 11
    E2 = 12
    F2 = 13
    G2 = 14
    H2 = 15
    C8 = 58
    D8 = 59
    E8 = 60
    F8 = 61
    G8 = 62
    A8 = 56
    B8 = 57
    H8 = 63

# Castling rights
class CastlingRights(IntEnum):
    NONE = 0
    WHITE_KINGSIDE = 1
    WHITE_QUEENSIDE = 2
    BLACK_KINGSIDE = 4
    BLACK_QUEENSIDE = 8
    WHITE_BOTH = 3
    BLACK_BOTH = 12
    ALL = 15

# Bitboard masks for files
FILE_A_BB: Final[int] = 0x0101010101010101
FILE_B_BB: Final[int] = 0x0202020202020202
FILE_C_BB: Final[int] = 0x0404040404040404
FILE_D_BB: Final[int] = 0x0808080808080808
FILE_E_BB: Final[int] = 0x1010101010101010
FILE_F_BB: Final[int] = 0x2020202020202020
FILE_G_BB: Final[int] = 0x4040404040404040
FILE_H_BB: Final[int] = 0x8080808080808080

# Bitboard masks for ranks
RANK_1_BB: Final[int] = 0x00000000000000FF
RANK_2_BB: Final[int] = 0x000000000000FF00
RANK_3_BB: Final[int] = 0x0000000000FF0000
RANK_4_BB: Final[int] = 0x00000000FF000000
RANK_5_BB: Final[int] = 0x000000FF00000000
RANK_6_BB: Final[int] = 0x0000FF0000000000
RANK_7_BB: Final[int] = 0x00FF000000000000
RANK_8_BB: Final[int] = 0xFF00000000000000

# Initial position FEN
INITIAL_FEN: Final[str] = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

# Material values (centipawns)
MATERIAL_VALUES: Final[dict[PieceType, int]] = {
    PieceType.PAWN: 100,
    PieceType.KNIGHT: 320,
    PieceType.BISHOP: 330,
    PieceType.ROOK: 500,
    PieceType.QUEEN: 900,
    PieceType.KING: 0,  # King has no material value
}

# Move flags for special moves
class MoveFlags(IntEnum):
    QUIET = 0
    CAPTURE = 1
    DOUBLE_PAWN_PUSH = 2
    EN_PASSANT = 3
    KINGSIDE_CASTLE = 4
    QUEENSIDE_CASTLE = 5
    PROMOTION_KNIGHT = 6
    PROMOTION_BISHOP = 7
    PROMOTION_ROOK = 8
    PROMOTION_QUEEN = 9

# Utility functions
def square_to_coords(square: int) -> tuple[int, int]:
    """Convert square index (0-63) to file, rank coordinates."""
    return square & 7, square >> 3

def coords_to_square(file: int, rank: int) -> int:
    """Convert file, rank coordinates to square index (0-63)."""
    return rank * 8 + file

def square_to_algebraic(square: int) -> str:
    """Convert square index to algebraic notation (e.g., 0 -> 'a1')."""
    file, rank = square_to_coords(square)
    return f"{'abcdefgh'[file]}{rank + 1}"

def algebraic_to_square(algebraic: str) -> int:
    """Convert algebraic notation to square index (e.g., 'a1' -> 0)."""
    if len(algebraic) != 2:
        raise ValueError(f"Invalid algebraic notation: {algebraic}")
    file = ord(algebraic[0]) - ord('a')
    rank = int(algebraic[1]) - 1
    if not (0 <= file < 8 and 0 <= rank < 8):
        raise ValueError(f"Invalid algebraic notation: {algebraic}")
    return coords_to_square(file, rank)