"""Tests for make/unmake move mechanics."""

import pytest

from engine.constants import CastlingRights, Color, MoveFlags, Piece, PieceType, Square
from engine.make_unmake import MoveStack, make_move, unmake_move
from engine.move import Move
from engine.state import GameState, create_initial_position


class TestMakeUnmake:
    """Test make and unmake move mechanics."""

    def test_simple_move(self) -> None:
        """Test making and unmaking a simple move."""
        state = create_initial_position()
        original_fen = state.to_fen()
        
        # Move e2-e4
        move = Move(
            from_square=12,  # E2
            to_square=28,    # E4
            moving_piece=Piece.WHITE_PAWN,
            flags=MoveFlags.DOUBLE_PAWN_PUSH,
        )
        
        undo = make_move(state, move)
        
        # Check piece moved
        assert state.get_piece_at(12) == Piece.EMPTY
        assert state.get_piece_at(28) == Piece.WHITE_PAWN
        
        # Check en passant square set
        assert state.en_passant_square == 20  # E3
        
        # Check side to move changed
        assert state.side_to_move == Color.BLACK
        
        # Unmake move
        unmake_move(state, undo)
        
        # Check position restored
        assert state.to_fen() == original_fen
        assert state.get_piece_at(12) == Piece.WHITE_PAWN
        assert state.get_piece_at(28) == Piece.EMPTY
        assert state.side_to_move == Color.WHITE
        assert state.en_passant_square == -1

    def test_capture(self) -> None:
        """Test making and unmaking a capture."""
        state = GameState()
        state.from_fen("rnbqkbnr/ppp1pppp/8/3p4/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2")
        original_fen = state.to_fen()
        
        # Capture d5 with e4
        move = Move(
            from_square=28,  # E4
            to_square=35,    # D5
            moving_piece=Piece.WHITE_PAWN,
            captured_piece=Piece.BLACK_PAWN,
            flags=MoveFlags.CAPTURE,
        )
        
        undo = make_move(state, move)
        
        assert state.get_piece_at(28) == Piece.EMPTY
        assert state.get_piece_at(35) == Piece.WHITE_PAWN
        assert state.halfmove_clock == 0  # Reset on capture
        
        unmake_move(state, undo)
        
        assert state.to_fen() == original_fen
        assert state.get_piece_at(28) == Piece.WHITE_PAWN
        assert state.get_piece_at(35) == Piece.BLACK_PAWN

    def test_promotion(self) -> None:
        """Test pawn promotion."""
        state = GameState()
        state.from_fen("8/P7/8/8/8/8/8/8 w - - 0 1")
        
        # Promote to queen
        move = Move(
            from_square=48,  # A7
            to_square=56,    # A8
            moving_piece=Piece.WHITE_PAWN,
            promotion_piece=PieceType.QUEEN,
            flags=MoveFlags.PROMOTION_QUEEN,
        )
        
        undo = make_move(state, move)
        
        assert state.get_piece_at(48) == Piece.EMPTY
        assert state.get_piece_at(56) == Piece.WHITE_QUEEN
        
        unmake_move(state, undo)
        
        assert state.get_piece_at(48) == Piece.WHITE_PAWN
        assert state.get_piece_at(56) == Piece.EMPTY

    def test_en_passant(self) -> None:
        """Test en passant capture."""
        state = GameState()
        state.from_fen("8/8/8/3pP3/8/8/8/8 w - d6 0 1")
        
        # En passant capture
        move = Move(
            from_square=36,  # E5
            to_square=43,    # D6
            moving_piece=Piece.WHITE_PAWN,
            captured_piece=Piece.BLACK_PAWN,
            flags=MoveFlags.EN_PASSANT,
        )
        
        undo = make_move(state, move)
        
        assert state.get_piece_at(36) == Piece.EMPTY  # E5
        assert state.get_piece_at(43) == Piece.WHITE_PAWN  # D6
        assert state.get_piece_at(35) == Piece.EMPTY  # D5 (captured pawn)
        
        unmake_move(state, undo)
        
        assert state.get_piece_at(36) == Piece.WHITE_PAWN  # E5
        assert state.get_piece_at(43) == Piece.EMPTY  # D6
        assert state.get_piece_at(35) == Piece.BLACK_PAWN  # D5

    def test_kingside_castle(self) -> None:
        """Test kingside castling."""
        state = GameState()
        state.from_fen("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
        
        # White kingside castle
        move = Move(
            from_square=Square.E1,
            to_square=Square.G1,
            moving_piece=Piece.WHITE_KING,
            flags=MoveFlags.KINGSIDE_CASTLE,
        )
        
        undo = make_move(state, move)
        
        assert state.get_piece_at(Square.E1) == Piece.EMPTY
        assert state.get_piece_at(Square.G1) == Piece.WHITE_KING
        assert state.get_piece_at(Square.H1) == Piece.EMPTY
        assert state.get_piece_at(Square.F1) == Piece.WHITE_ROOK
        assert state.castling_rights & CastlingRights.WHITE_BOTH == 0
        
        unmake_move(state, undo)
        
        assert state.get_piece_at(Square.E1) == Piece.WHITE_KING
        assert state.get_piece_at(Square.G1) == Piece.EMPTY
        assert state.get_piece_at(Square.H1) == Piece.WHITE_ROOK
        assert state.get_piece_at(Square.F1) == Piece.EMPTY
        assert state.castling_rights == CastlingRights.ALL

    def test_queenside_castle(self) -> None:
        """Test queenside castling."""
        state = GameState()
        state.from_fen("r3k2r/8/8/8/8/8/8/R3K2R b KQkq - 0 1")
        
        # Black queenside castle
        move = Move(
            from_square=Square.E8,
            to_square=Square.C8,
            moving_piece=Piece.BLACK_KING,
            flags=MoveFlags.QUEENSIDE_CASTLE,
        )
        
        undo = make_move(state, move)
        
        assert state.get_piece_at(Square.E8) == Piece.EMPTY
        assert state.get_piece_at(Square.C8) == Piece.BLACK_KING
        assert state.get_piece_at(Square.A8) == Piece.EMPTY
        assert state.get_piece_at(Square.D8) == Piece.BLACK_ROOK
        assert state.castling_rights & CastlingRights.BLACK_BOTH == 0
        
        unmake_move(state, undo)
        
        assert state.get_piece_at(Square.E8) == Piece.BLACK_KING
        assert state.get_piece_at(Square.C8) == Piece.EMPTY
        assert state.get_piece_at(Square.A8) == Piece.BLACK_ROOK
        assert state.get_piece_at(Square.D8) == Piece.EMPTY
        assert state.castling_rights == CastlingRights.ALL

    def test_castling_rights_update(self) -> None:
        """Test castling rights are updated correctly."""
        state = GameState()
        state.from_fen("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
        
        # Move white king
        move = Move(
            from_square=Square.E1,
            to_square=Square.E2,
            moving_piece=Piece.WHITE_KING,
        )
        
        undo = make_move(state, move)
        assert state.castling_rights & CastlingRights.WHITE_BOTH == 0
        assert state.castling_rights & CastlingRights.BLACK_BOTH == CastlingRights.BLACK_BOTH
        
        unmake_move(state, undo)
        assert state.castling_rights == CastlingRights.ALL

    def test_move_stack(self) -> None:
        """Test move stack operations."""
        stack = MoveStack()
        state = create_initial_position()
        
        moves = [
            Move(12, 28, Piece.WHITE_PAWN, flags=MoveFlags.DOUBLE_PAWN_PUSH),  # e2-e4
            Move(52, 36, Piece.BLACK_PAWN, flags=MoveFlags.DOUBLE_PAWN_PUSH),  # e7-e5
            Move(6, 21, Piece.WHITE_KNIGHT),  # g1-f3
        ]
        
        # Make all moves
        for move in moves:
            undo = make_move(state, move)
            stack.push(undo)
        
        assert len(stack) == 3
        
        # Unmake all moves
        while stack:
            undo = stack.pop()
            if undo:
                unmake_move(state, undo)
        
        # Should be back to initial position
        assert state.to_fen() == create_initial_position().to_fen()

    def test_hash_consistency(self) -> None:
        """Test that hash is properly updated and restored."""
        state = create_initial_position()
        original_hash = state.hash_value
        
        move = Move(
            from_square=12,
            to_square=28,
            moving_piece=Piece.WHITE_PAWN,
            flags=MoveFlags.DOUBLE_PAWN_PUSH,
        )
        
        undo = make_move(state, move)
        assert state.hash_value != original_hash
        
        unmake_move(state, undo)
        assert state.hash_value == original_hash