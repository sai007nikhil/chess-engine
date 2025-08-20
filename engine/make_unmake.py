"""Make and unmake move mechanics."""

from dataclasses import dataclass
from typing import Optional

from engine.bitboards import clear_bit, set_bit
from engine.constants import CastlingRights, Color, Piece, PieceType, Square
from engine.move import Move, MoveFlags
from engine.state import GameState
from engine.zobrist import update_hash_move


@dataclass
class MoveUndo:
    """Information needed to undo a move."""

    move: Move
    captured_piece: Piece
    old_castling_rights: int
    old_en_passant_square: int
    old_halfmove_clock: int
    old_hash: int


class MoveStack:
    """Stack for move undo information."""

    def __init__(self) -> None:
        """Initialize empty move stack."""
        self.stack: list[MoveUndo] = []

    def push(self, undo: MoveUndo) -> None:
        """Push undo information onto stack."""
        self.stack.append(undo)

    def pop(self) -> Optional[MoveUndo]:
        """Pop undo information from stack."""
        if self.stack:
            return self.stack.pop()
        return None

    def clear(self) -> None:
        """Clear the stack."""
        self.stack.clear()

    def __len__(self) -> int:
        """Get stack size."""
        return len(self.stack)


def make_move(state: GameState, move: Move) -> MoveUndo:
    """Make a move on the board and return undo information."""
    # Save undo information
    undo = MoveUndo(
        move=move,
        captured_piece=move.captured_piece,
        old_castling_rights=state.castling_rights,
        old_en_passant_square=state.en_passant_square,
        old_halfmove_clock=state.halfmove_clock,
        old_hash=state.hash_value,
    )

    # Clear source square
    state.bitboards[move.moving_piece] = clear_bit(
        state.bitboards[move.moving_piece], move.from_square
    )

    # Handle captures
    if move.captured_piece != Piece.EMPTY:
        state.bitboards[move.captured_piece] = clear_bit(
            state.bitboards[move.captured_piece], move.to_square
        )
        state.halfmove_clock = 0  # Reset on capture
    else:
        state.halfmove_clock += 1

    # Place piece on destination (or promoted piece)
    if move.promotion_piece is not None:
        # Promotion: place promoted piece
        # Map promotion piece type to the actual piece
        if move.moving_piece == Piece.WHITE_PAWN:
            piece_map = {
                PieceType.KNIGHT: Piece.WHITE_KNIGHT,
                PieceType.BISHOP: Piece.WHITE_BISHOP,
                PieceType.ROOK: Piece.WHITE_ROOK,
                PieceType.QUEEN: Piece.WHITE_QUEEN,
            }
        else:  # BLACK_PAWN
            piece_map = {
                PieceType.KNIGHT: Piece.BLACK_KNIGHT,
                PieceType.BISHOP: Piece.BLACK_BISHOP,
                PieceType.ROOK: Piece.BLACK_ROOK,
                PieceType.QUEEN: Piece.BLACK_QUEEN,
            }
        promoted_piece = piece_map[move.promotion_piece]
        state.bitboards[promoted_piece] = set_bit(
            state.bitboards[promoted_piece], move.to_square
        )
    else:
        # Normal move: place moving piece
        state.bitboards[move.moving_piece] = set_bit(
            state.bitboards[move.moving_piece], move.to_square
        )

    # Handle special moves
    if move.flags == MoveFlags.DOUBLE_PAWN_PUSH:
        # Set en passant square
        if move.moving_piece == Piece.WHITE_PAWN:
            state.en_passant_square = move.from_square + 8
        else:
            state.en_passant_square = move.from_square - 8
        state.halfmove_clock = 0  # Reset on pawn move
    else:
        state.en_passant_square = -1

    if move.flags == MoveFlags.EN_PASSANT:
        # Remove captured pawn
        if move.moving_piece == Piece.WHITE_PAWN:
            captured_square = move.to_square - 8
            state.bitboards[Piece.BLACK_PAWN] = clear_bit(
                state.bitboards[Piece.BLACK_PAWN], captured_square
            )
        else:
            captured_square = move.to_square + 8
            state.bitboards[Piece.WHITE_PAWN] = clear_bit(
                state.bitboards[Piece.WHITE_PAWN], captured_square
            )
        state.halfmove_clock = 0  # Reset on pawn move

    if move.flags == MoveFlags.KINGSIDE_CASTLE:
        # Move rook for kingside castling
        if move.moving_piece == Piece.WHITE_KING:
            state.bitboards[Piece.WHITE_ROOK] = clear_bit(
                state.bitboards[Piece.WHITE_ROOK], Square.H1
            )
            state.bitboards[Piece.WHITE_ROOK] = set_bit(
                state.bitboards[Piece.WHITE_ROOK], Square.F1
            )
        else:
            state.bitboards[Piece.BLACK_ROOK] = clear_bit(
                state.bitboards[Piece.BLACK_ROOK], Square.H8
            )
            state.bitboards[Piece.BLACK_ROOK] = set_bit(
                state.bitboards[Piece.BLACK_ROOK], Square.F8
            )

    if move.flags == MoveFlags.QUEENSIDE_CASTLE:
        # Move rook for queenside castling
        if move.moving_piece == Piece.WHITE_KING:
            state.bitboards[Piece.WHITE_ROOK] = clear_bit(
                state.bitboards[Piece.WHITE_ROOK], Square.A1
            )
            state.bitboards[Piece.WHITE_ROOK] = set_bit(
                state.bitboards[Piece.WHITE_ROOK], Square.D1
            )
        else:
            state.bitboards[Piece.BLACK_ROOK] = clear_bit(
                state.bitboards[Piece.BLACK_ROOK], Square.A8
            )
            state.bitboards[Piece.BLACK_ROOK] = set_bit(
                state.bitboards[Piece.BLACK_ROOK], Square.D8
            )

    # Update castling rights
    new_castling = state.castling_rights

    # King moves remove all castling rights for that side
    if move.moving_piece == Piece.WHITE_KING:
        new_castling &= ~CastlingRights.WHITE_BOTH
    elif move.moving_piece == Piece.BLACK_KING:
        new_castling &= ~CastlingRights.BLACK_BOTH

    # Rook moves remove specific castling rights
    if move.moving_piece == Piece.WHITE_ROOK:
        if move.from_square == Square.A1:
            new_castling &= ~CastlingRights.WHITE_QUEENSIDE
        elif move.from_square == Square.H1:
            new_castling &= ~CastlingRights.WHITE_KINGSIDE
    elif move.moving_piece == Piece.BLACK_ROOK:
        if move.from_square == Square.A8:
            new_castling &= ~CastlingRights.BLACK_QUEENSIDE
        elif move.from_square == Square.H8:
            new_castling &= ~CastlingRights.BLACK_KINGSIDE

    # Captures on corner squares remove castling rights
    if move.to_square == Square.A1:
        new_castling &= ~CastlingRights.WHITE_QUEENSIDE
    elif move.to_square == Square.H1:
        new_castling &= ~CastlingRights.WHITE_KINGSIDE
    elif move.to_square == Square.A8:
        new_castling &= ~CastlingRights.BLACK_QUEENSIDE
    elif move.to_square == Square.H8:
        new_castling &= ~CastlingRights.BLACK_KINGSIDE

    state.castling_rights = new_castling

    # Reset halfmove clock on pawn moves
    if move.moving_piece in (Piece.WHITE_PAWN, Piece.BLACK_PAWN):
        state.halfmove_clock = 0

    # Update side to move
    state.side_to_move = Color.BLACK if state.side_to_move == Color.WHITE else Color.WHITE

    # Increment fullmove number after Black's move
    if state.side_to_move == Color.WHITE:
        state.fullmove_number += 1

    # Update aggregates
    state._update_aggregates()

    # Update Zobrist hash
    state.hash_value = update_hash_move(
        state.hash_value,
        move.from_square,
        move.to_square,
        move.moving_piece,
        move.captured_piece,
        undo.old_castling_rights,
        state.castling_rights,
        undo.old_en_passant_square,
        state.en_passant_square,
        Color.WHITE if state.side_to_move == Color.BLACK else Color.BLACK,
    )

    return undo


def unmake_move(state: GameState, undo: MoveUndo) -> None:
    """Unmake a move using undo information."""
    move = undo.move

    # Restore side to move
    state.side_to_move = Color.BLACK if state.side_to_move == Color.WHITE else Color.WHITE

    # Restore fullmove number
    if state.side_to_move == Color.BLACK:
        state.fullmove_number -= 1

    # Restore piece to source square
    state.bitboards[move.moving_piece] = set_bit(
        state.bitboards[move.moving_piece], move.from_square
    )

    # Remove piece from destination (or promoted piece)
    if move.promotion_piece is not None:
        # Remove promoted piece
        # Map promotion piece type to the actual piece
        if move.moving_piece == Piece.WHITE_PAWN:
            piece_map = {
                PieceType.KNIGHT: Piece.WHITE_KNIGHT,
                PieceType.BISHOP: Piece.WHITE_BISHOP,
                PieceType.ROOK: Piece.WHITE_ROOK,
                PieceType.QUEEN: Piece.WHITE_QUEEN,
            }
        else:  # BLACK_PAWN
            piece_map = {
                PieceType.KNIGHT: Piece.BLACK_KNIGHT,
                PieceType.BISHOP: Piece.BLACK_BISHOP,
                PieceType.ROOK: Piece.BLACK_ROOK,
                PieceType.QUEEN: Piece.BLACK_QUEEN,
            }
        promoted_piece = piece_map[move.promotion_piece]
        state.bitboards[promoted_piece] = clear_bit(
            state.bitboards[promoted_piece], move.to_square
        )
    else:
        # Remove moving piece from destination
        state.bitboards[move.moving_piece] = clear_bit(
            state.bitboards[move.moving_piece], move.to_square
        )

    # Restore captured piece
    if move.captured_piece != Piece.EMPTY and move.flags != MoveFlags.EN_PASSANT:
        state.bitboards[move.captured_piece] = set_bit(
            state.bitboards[move.captured_piece], move.to_square
        )

    # Handle special moves
    if move.flags == MoveFlags.EN_PASSANT:
        # Restore captured pawn
        if move.moving_piece == Piece.WHITE_PAWN:
            captured_square = move.to_square - 8
            state.bitboards[Piece.BLACK_PAWN] = set_bit(
                state.bitboards[Piece.BLACK_PAWN], captured_square
            )
        else:
            captured_square = move.to_square + 8
            state.bitboards[Piece.WHITE_PAWN] = set_bit(
                state.bitboards[Piece.WHITE_PAWN], captured_square
            )

    if move.flags == MoveFlags.KINGSIDE_CASTLE:
        # Restore rook for kingside castling
        if move.moving_piece == Piece.WHITE_KING:
            state.bitboards[Piece.WHITE_ROOK] = clear_bit(
                state.bitboards[Piece.WHITE_ROOK], Square.F1
            )
            state.bitboards[Piece.WHITE_ROOK] = set_bit(
                state.bitboards[Piece.WHITE_ROOK], Square.H1
            )
        else:
            state.bitboards[Piece.BLACK_ROOK] = clear_bit(
                state.bitboards[Piece.BLACK_ROOK], Square.F8
            )
            state.bitboards[Piece.BLACK_ROOK] = set_bit(
                state.bitboards[Piece.BLACK_ROOK], Square.H8
            )

    if move.flags == MoveFlags.QUEENSIDE_CASTLE:
        # Restore rook for queenside castling
        if move.moving_piece == Piece.WHITE_KING:
            state.bitboards[Piece.WHITE_ROOK] = clear_bit(
                state.bitboards[Piece.WHITE_ROOK], Square.D1
            )
            state.bitboards[Piece.WHITE_ROOK] = set_bit(
                state.bitboards[Piece.WHITE_ROOK], Square.A1
            )
        else:
            state.bitboards[Piece.BLACK_ROOK] = clear_bit(
                state.bitboards[Piece.BLACK_ROOK], Square.D8
            )
            state.bitboards[Piece.BLACK_ROOK] = set_bit(
                state.bitboards[Piece.BLACK_ROOK], Square.A8
            )

    # Restore game state
    state.castling_rights = undo.old_castling_rights
    state.en_passant_square = undo.old_en_passant_square
    state.halfmove_clock = undo.old_halfmove_clock
    state.hash_value = undo.old_hash

    # Update aggregates
    state._update_aggregates()