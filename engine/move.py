"""Move representation and encoding."""

from dataclasses import dataclass
from typing import Optional

from engine.constants import MoveFlags, Piece, PieceType, square_to_algebraic


@dataclass
class Move:
    """Chess move representation."""

    from_square: int
    to_square: int
    moving_piece: Piece
    captured_piece: Piece = Piece.EMPTY
    promotion_piece: Optional[PieceType] = None
    flags: MoveFlags = MoveFlags.QUIET

    def encode(self) -> int:
        """Encode move as 32-bit integer.
        
        Bit layout:
        0-5:   from square (6 bits)
        6-11:  to square (6 bits)
        12-15: moving piece (4 bits)
        16-19: captured piece (4 bits)
        20-22: promotion piece (3 bits, 0 if none)
        23-26: flags (4 bits)
        27-31: reserved
        """
        encoded = 0
        encoded |= self.from_square & 0x3F
        encoded |= (self.to_square & 0x3F) << 6
        encoded |= (self.moving_piece & 0xF) << 12
        encoded |= ((self.captured_piece + 1) & 0xF) << 16  # +1 to handle EMPTY=-1
        
        promo = 0
        if self.promotion_piece is not None:
            promo = self.promotion_piece + 1  # +1 to distinguish from no promotion
        encoded |= (promo & 0x7) << 20
        
        encoded |= (self.flags & 0xF) << 23
        
        return encoded

    @classmethod
    def decode(cls, encoded: int) -> "Move":
        """Decode move from 32-bit integer."""
        from_square = encoded & 0x3F
        to_square = (encoded >> 6) & 0x3F
        moving_piece = Piece((encoded >> 12) & 0xF)
        captured_piece = Piece(((encoded >> 16) & 0xF) - 1)  # -1 to restore EMPTY=-1
        
        promo = (encoded >> 20) & 0x7
        promotion_piece = None if promo == 0 else PieceType(promo - 1)
        
        flags = MoveFlags((encoded >> 23) & 0xF)
        
        return cls(
            from_square=from_square,
            to_square=to_square,
            moving_piece=moving_piece,
            captured_piece=captured_piece,
            promotion_piece=promotion_piece,
            flags=flags,
        )

    def to_uci(self) -> str:
        """Convert move to UCI notation."""
        uci = square_to_algebraic(self.from_square) + square_to_algebraic(self.to_square)
        
        if self.promotion_piece is not None:
            piece_chars = {
                PieceType.KNIGHT: 'n',
                PieceType.BISHOP: 'b',
                PieceType.ROOK: 'r',
                PieceType.QUEEN: 'q',
            }
            uci += piece_chars.get(self.promotion_piece, '')
        
        return uci

    def is_capture(self) -> bool:
        """Check if move is a capture."""
        return self.captured_piece != Piece.EMPTY or self.flags == MoveFlags.EN_PASSANT

    def is_promotion(self) -> bool:
        """Check if move is a promotion."""
        return self.promotion_piece is not None

    def is_castle(self) -> bool:
        """Check if move is castling."""
        return self.flags in (MoveFlags.KINGSIDE_CASTLE, MoveFlags.QUEENSIDE_CASTLE)

    def is_en_passant(self) -> bool:
        """Check if move is en passant."""
        return self.flags == MoveFlags.EN_PASSANT

    def is_double_pawn_push(self) -> bool:
        """Check if move is a double pawn push."""
        return self.flags == MoveFlags.DOUBLE_PAWN_PUSH

    def __str__(self) -> str:
        """String representation."""
        return self.to_uci()

    def __repr__(self) -> str:
        """Debug representation."""
        return f"Move({self.to_uci()}, piece={self.moving_piece}, flags={self.flags})"