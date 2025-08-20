"""Tests for move representation."""

import pytest

from engine.constants import MoveFlags, Piece, PieceType
from engine.move import Move


class TestMove:
    """Test move representation."""

    def test_move_encoding_decoding(self) -> None:
        """Test move encoding and decoding."""
        # Simple quiet move
        move = Move(
            from_square=12,  # E2
            to_square=28,    # E4
            moving_piece=Piece.WHITE_PAWN,
            flags=MoveFlags.QUIET,
        )
        encoded = move.encode()
        decoded = Move.decode(encoded)
        
        assert decoded.from_square == move.from_square
        assert decoded.to_square == move.to_square
        assert decoded.moving_piece == move.moving_piece
        assert decoded.captured_piece == move.captured_piece
        assert decoded.promotion_piece == move.promotion_piece
        assert decoded.flags == move.flags

    def test_capture_encoding(self) -> None:
        """Test capture move encoding."""
        move = Move(
            from_square=28,
            to_square=35,
            moving_piece=Piece.WHITE_KNIGHT,
            captured_piece=Piece.BLACK_PAWN,
            flags=MoveFlags.CAPTURE,
        )
        encoded = move.encode()
        decoded = Move.decode(encoded)
        
        assert decoded.captured_piece == Piece.BLACK_PAWN
        assert decoded.is_capture()

    def test_promotion_encoding(self) -> None:
        """Test promotion move encoding."""
        move = Move(
            from_square=48,
            to_square=56,
            moving_piece=Piece.WHITE_PAWN,
            promotion_piece=PieceType.QUEEN,
            flags=MoveFlags.PROMOTION_QUEEN,
        )
        encoded = move.encode()
        decoded = Move.decode(encoded)
        
        assert decoded.promotion_piece == PieceType.QUEEN
        assert decoded.is_promotion()

    def test_castling_encoding(self) -> None:
        """Test castling move encoding."""
        # White kingside castle
        move = Move(
            from_square=4,   # E1
            to_square=6,     # G1
            moving_piece=Piece.WHITE_KING,
            flags=MoveFlags.KINGSIDE_CASTLE,
        )
        encoded = move.encode()
        decoded = Move.decode(encoded)
        
        assert decoded.flags == MoveFlags.KINGSIDE_CASTLE
        assert decoded.is_castle()

    def test_en_passant_encoding(self) -> None:
        """Test en passant move encoding."""
        move = Move(
            from_square=35,
            to_square=42,
            moving_piece=Piece.WHITE_PAWN,
            captured_piece=Piece.BLACK_PAWN,
            flags=MoveFlags.EN_PASSANT,
        )
        encoded = move.encode()
        decoded = Move.decode(encoded)
        
        assert decoded.flags == MoveFlags.EN_PASSANT
        assert decoded.is_en_passant()
        assert decoded.is_capture()

    def test_uci_notation(self) -> None:
        """Test UCI notation generation."""
        # Normal move
        move = Move(
            from_square=12,  # E2
            to_square=28,    # E4
            moving_piece=Piece.WHITE_PAWN,
        )
        assert move.to_uci() == "e2e4"
        
        # Promotion
        move = Move(
            from_square=48,  # A7
            to_square=56,    # A8
            moving_piece=Piece.WHITE_PAWN,
            promotion_piece=PieceType.QUEEN,
        )
        assert move.to_uci() == "a7a8q"
        
        # Knight promotion
        move = Move(
            from_square=55,  # H7
            to_square=63,    # H8
            moving_piece=Piece.WHITE_PAWN,
            promotion_piece=PieceType.KNIGHT,
        )
        assert move.to_uci() == "h7h8n"

    def test_move_flags(self) -> None:
        """Test move flag detection methods."""
        # Capture
        move = Move(
            from_square=0,
            to_square=8,
            moving_piece=Piece.WHITE_ROOK,
            captured_piece=Piece.BLACK_PAWN,
        )
        assert move.is_capture()
        assert not move.is_promotion()
        assert not move.is_castle()
        
        # Double pawn push
        move = Move(
            from_square=8,
            to_square=24,
            moving_piece=Piece.WHITE_PAWN,
            flags=MoveFlags.DOUBLE_PAWN_PUSH,
        )
        assert move.is_double_pawn_push()
        assert not move.is_capture()