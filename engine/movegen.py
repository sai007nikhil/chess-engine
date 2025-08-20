"""Legal move generation for chess engine."""

from typing import Iterator

from engine.bitboards import (
    KING_ATTACKS,
    KNIGHT_ATTACKS,
    Rays,
    clear_bit,
    get_bit,
    get_lsb,
    iterate_bits,
    shift_east,
    shift_north,
    shift_north_east,
    shift_north_west,
    shift_south,
    shift_south_east,
    shift_south_west,
    shift_west,
)
from engine.constants import (
    CastlingRights,
    Color,
    FILE_A_BB,
    FILE_H_BB,
    MoveFlags,
    Piece,
    PieceType,
    RANK_2_BB,
    RANK_4_BB,
    RANK_5_BB,
    RANK_7_BB,
    Square,
)
from engine.make_unmake import make_move, unmake_move
from engine.move import Move
from engine.state import GameState


def get_ray_attacks(from_square: int, occupied: int, ray: list[int]) -> int:
    """Get attacks along a ray considering blockers."""
    attacks = ray[from_square]
    blocker = attacks & occupied
    
    if blocker:
        # Find the first blocker
        first_blocker = get_lsb(blocker)
        # Mask off squares beyond the blocker
        attacks &= ((1 << first_blocker) | ((1 << first_blocker) - 1))
    
    return attacks


def is_square_attacked(state: GameState, square: int, by_color: Color) -> bool:
    """Check if a square is attacked by the given color."""
    if by_color == Color.WHITE:
        # Check white pawn attacks
        if square >= 8:  # Not on rank 1
            if square % 8 > 0:  # Not A-file
                if get_bit(state.bitboards[Piece.WHITE_PAWN], square - 9):
                    return True
            if square % 8 < 7:  # Not H-file
                if get_bit(state.bitboards[Piece.WHITE_PAWN], square - 7):
                    return True

        # Check white knight attacks
        if state.bitboards[Piece.WHITE_KNIGHT] & KNIGHT_ATTACKS[square]:
            return True

        # Check white king attacks
        if state.bitboards[Piece.WHITE_KING] & KING_ATTACKS[square]:
            return True

        # Check white sliding pieces
        # Bishop/Queen diagonals
        for direction, shift_amount in [(9, 'ne'), (7, 'nw'), (-7, 'se'), (-9, 'sw')]:
            current_sq = square
            while True:
                if direction == 9:  # NE
                    if current_sq % 8 == 7 or current_sq >= 56:
                        break
                    current_sq += 9
                elif direction == 7:  # NW
                    if current_sq % 8 == 0 or current_sq >= 56:
                        break
                    current_sq += 7
                elif direction == -7:  # SE
                    if current_sq % 8 == 7 or current_sq < 8:
                        break
                    current_sq -= 7
                elif direction == -9:  # SW
                    if current_sq % 8 == 0 or current_sq < 8:
                        break
                    current_sq -= 9
                
                if current_sq < 0 or current_sq > 63:
                    break
                    
                piece = state.get_piece_at(current_sq)
                if piece != Piece.EMPTY:
                    if piece in [Piece.WHITE_BISHOP, Piece.WHITE_QUEEN]:
                        return True
                    break

        # Rook/Queen orthogonals
        for direction in [8, -8, 1, -1]:
            current_sq = square
            while True:
                if direction == 8:  # North
                    if current_sq >= 56:
                        break
                    current_sq += 8
                elif direction == -8:  # South
                    if current_sq < 8:
                        break
                    current_sq -= 8
                elif direction == 1:  # East
                    if current_sq % 8 == 7:
                        break
                    current_sq += 1
                elif direction == -1:  # West
                    if current_sq % 8 == 0:
                        break
                    current_sq -= 1
                
                if current_sq < 0 or current_sq > 63:
                    break
                    
                piece = state.get_piece_at(current_sq)
                if piece != Piece.EMPTY:
                    if piece in [Piece.WHITE_ROOK, Piece.WHITE_QUEEN]:
                        return True
                    break

    else:  # BLACK attacking
        # Check black pawn attacks
        if square <= 55:  # Not on rank 8
            if square % 8 > 0:  # Not A-file
                if get_bit(state.bitboards[Piece.BLACK_PAWN], square + 7):
                    return True
            if square % 8 < 7:  # Not H-file
                if get_bit(state.bitboards[Piece.BLACK_PAWN], square + 9):
                    return True

        # Check black knight attacks
        if state.bitboards[Piece.BLACK_KNIGHT] & KNIGHT_ATTACKS[square]:
            return True

        # Check black king attacks
        if state.bitboards[Piece.BLACK_KING] & KING_ATTACKS[square]:
            return True

        # Check black sliding pieces
        # Bishop/Queen diagonals
        for direction, shift_amount in [(9, 'ne'), (7, 'nw'), (-7, 'se'), (-9, 'sw')]:
            current_sq = square
            while True:
                if direction == 9:  # NE
                    if current_sq % 8 == 7 or current_sq >= 56:
                        break
                    current_sq += 9
                elif direction == 7:  # NW
                    if current_sq % 8 == 0 or current_sq >= 56:
                        break
                    current_sq += 7
                elif direction == -7:  # SE
                    if current_sq % 8 == 7 or current_sq < 8:
                        break
                    current_sq -= 7
                elif direction == -9:  # SW
                    if current_sq % 8 == 0 or current_sq < 8:
                        break
                    current_sq -= 9
                
                if current_sq < 0 or current_sq > 63:
                    break
                    
                piece = state.get_piece_at(current_sq)
                if piece != Piece.EMPTY:
                    if piece in [Piece.BLACK_BISHOP, Piece.BLACK_QUEEN]:
                        return True
                    break

        # Rook/Queen orthogonals
        for direction in [8, -8, 1, -1]:
            current_sq = square
            while True:
                if direction == 8:  # North
                    if current_sq >= 56:
                        break
                    current_sq += 8
                elif direction == -8:  # South
                    if current_sq < 8:
                        break
                    current_sq -= 8
                elif direction == 1:  # East
                    if current_sq % 8 == 7:
                        break
                    current_sq += 1
                elif direction == -1:  # West
                    if current_sq % 8 == 0:
                        break
                    current_sq -= 1
                
                if current_sq < 0 or current_sq > 63:
                    break
                    
                piece = state.get_piece_at(current_sq)
                if piece != Piece.EMPTY:
                    if piece in [Piece.BLACK_ROOK, Piece.BLACK_QUEEN]:
                        return True
                    break

    return False


def is_in_check(state: GameState, color: Color) -> bool:
    """Check if the given color's king is in check."""
    king_piece = Piece.WHITE_KING if color == Color.WHITE else Piece.BLACK_KING
    king_bb = state.bitboards[king_piece]
    if king_bb == 0:
        return False
    king_square = get_lsb(king_bb)
    enemy_color = Color.BLACK if color == Color.WHITE else Color.WHITE
    return is_square_attacked(state, king_square, enemy_color)


def generate_pawn_moves(state: GameState) -> Iterator[Move]:
    """Generate all pawn moves for the side to move."""
    if state.side_to_move == Color.WHITE:
        pawns = state.bitboards[Piece.WHITE_PAWN]
        enemy_pieces = state.black_pieces
        
        # Single push
        single_push = shift_north(pawns) & ~state.all_pieces
        for to_square in iterate_bits(single_push):
            from_square = to_square - 8
            if to_square >= 56:  # Promotion
                for promo in [PieceType.QUEEN, PieceType.ROOK, PieceType.BISHOP, PieceType.KNIGHT]:
                    yield Move(from_square, to_square, Piece.WHITE_PAWN, promotion_piece=promo,
                             flags=MoveFlags.PROMOTION_QUEEN + (promo - PieceType.QUEEN))
            else:
                yield Move(from_square, to_square, Piece.WHITE_PAWN)

        # Double push - only from rank 2
        rank2_pawns = pawns & RANK_2_BB
        single_push_rank3 = shift_north(rank2_pawns) & ~state.all_pieces
        double_push = shift_north(single_push_rank3) & ~state.all_pieces
        for to_square in iterate_bits(double_push):
            from_square = to_square - 16
            yield Move(from_square, to_square, Piece.WHITE_PAWN, flags=MoveFlags.DOUBLE_PAWN_PUSH)

        # Captures
        # West captures (NW from pawn's perspective)
        west_captures = shift_north_west(pawns) & enemy_pieces
        for to_square in iterate_bits(west_captures):
            from_square = to_square - 7
            captured = state.get_piece_at(to_square)
            if to_square >= 56:  # Promotion capture
                for promo in [PieceType.QUEEN, PieceType.ROOK, PieceType.BISHOP, PieceType.KNIGHT]:
                    yield Move(from_square, to_square, Piece.WHITE_PAWN, captured, promo,
                             flags=MoveFlags.PROMOTION_QUEEN + (promo - PieceType.QUEEN))
            else:
                yield Move(from_square, to_square, Piece.WHITE_PAWN, captured, flags=MoveFlags.CAPTURE)

        # East captures (NE from pawn's perspective)
        east_captures = shift_north_east(pawns) & enemy_pieces
        for to_square in iterate_bits(east_captures):
            from_square = to_square - 9
            captured = state.get_piece_at(to_square)
            if to_square >= 56:  # Promotion capture
                for promo in [PieceType.QUEEN, PieceType.ROOK, PieceType.BISHOP, PieceType.KNIGHT]:
                    yield Move(from_square, to_square, Piece.WHITE_PAWN, captured, promo,
                             flags=MoveFlags.PROMOTION_QUEEN + (promo - PieceType.QUEEN))
            else:
                yield Move(from_square, to_square, Piece.WHITE_PAWN, captured, flags=MoveFlags.CAPTURE)

        # En passant
        if state.en_passant_square != -1 and 40 <= state.en_passant_square <= 47:  # Rank 6
            ep_square = state.en_passant_square
            # West en passant
            if ep_square % 8 > 0 and get_bit(pawns, ep_square - 9):
                yield Move(ep_square - 9, ep_square, Piece.WHITE_PAWN, Piece.BLACK_PAWN, flags=MoveFlags.EN_PASSANT)
            # East en passant
            if ep_square % 8 < 7 and get_bit(pawns, ep_square - 7):
                yield Move(ep_square - 7, ep_square, Piece.WHITE_PAWN, Piece.BLACK_PAWN, flags=MoveFlags.EN_PASSANT)

    else:  # BLACK
        pawns = state.bitboards[Piece.BLACK_PAWN]
        enemy_pieces = state.white_pieces
        
        # Single push
        single_push = shift_south(pawns) & ~state.all_pieces
        for to_square in iterate_bits(single_push):
            from_square = to_square + 8
            if to_square <= 7:  # Promotion
                for promo in [PieceType.QUEEN, PieceType.ROOK, PieceType.BISHOP, PieceType.KNIGHT]:
                    yield Move(from_square, to_square, Piece.BLACK_PAWN, promotion_piece=promo,
                             flags=MoveFlags.PROMOTION_QUEEN + (promo - PieceType.QUEEN))
            else:
                yield Move(from_square, to_square, Piece.BLACK_PAWN)

        # Double push - only from rank 7
        rank7_pawns = pawns & RANK_7_BB
        single_push_rank6 = shift_south(rank7_pawns) & ~state.all_pieces
        double_push = shift_south(single_push_rank6) & ~state.all_pieces
        for to_square in iterate_bits(double_push):
            from_square = to_square + 16
            yield Move(from_square, to_square, Piece.BLACK_PAWN, flags=MoveFlags.DOUBLE_PAWN_PUSH)

        # Captures
        # West captures (SW from pawn's perspective)
        west_captures = shift_south_west(pawns) & enemy_pieces
        for to_square in iterate_bits(west_captures):
            from_square = to_square + 9
            captured = state.get_piece_at(to_square)
            if to_square <= 7:  # Promotion capture
                for promo in [PieceType.QUEEN, PieceType.ROOK, PieceType.BISHOP, PieceType.KNIGHT]:
                    yield Move(from_square, to_square, Piece.BLACK_PAWN, captured, promo,
                             flags=MoveFlags.PROMOTION_QUEEN + (promo - PieceType.QUEEN))
            else:
                yield Move(from_square, to_square, Piece.BLACK_PAWN, captured, flags=MoveFlags.CAPTURE)

        # East captures (SE from pawn's perspective)
        east_captures = shift_south_east(pawns) & enemy_pieces
        for to_square in iterate_bits(east_captures):
            from_square = to_square + 7
            captured = state.get_piece_at(to_square)
            if to_square <= 7:  # Promotion capture
                for promo in [PieceType.QUEEN, PieceType.ROOK, PieceType.BISHOP, PieceType.KNIGHT]:
                    yield Move(from_square, to_square, Piece.BLACK_PAWN, captured, promo,
                             flags=MoveFlags.PROMOTION_QUEEN + (promo - PieceType.QUEEN))
            else:
                yield Move(from_square, to_square, Piece.BLACK_PAWN, captured, flags=MoveFlags.CAPTURE)

        # En passant
        if state.en_passant_square != -1 and 16 <= state.en_passant_square <= 23:  # Rank 3
            ep_square = state.en_passant_square
            # West en passant
            if ep_square % 8 > 0 and get_bit(pawns, ep_square + 7):
                yield Move(ep_square + 7, ep_square, Piece.BLACK_PAWN, Piece.WHITE_PAWN, flags=MoveFlags.EN_PASSANT)
            # East en passant
            if ep_square % 8 < 7 and get_bit(pawns, ep_square + 9):
                yield Move(ep_square + 9, ep_square, Piece.BLACK_PAWN, Piece.WHITE_PAWN, flags=MoveFlags.EN_PASSANT)


def generate_knight_moves(state: GameState) -> Iterator[Move]:
    """Generate all knight moves for the side to move."""
    if state.side_to_move == Color.WHITE:
        knights = state.bitboards[Piece.WHITE_KNIGHT]
        friendly_pieces = state.white_pieces
        piece = Piece.WHITE_KNIGHT
    else:
        knights = state.bitboards[Piece.BLACK_KNIGHT]
        friendly_pieces = state.black_pieces
        piece = Piece.BLACK_KNIGHT

    for from_square in iterate_bits(knights):
        attacks = KNIGHT_ATTACKS[from_square] & ~friendly_pieces
        for to_square in iterate_bits(attacks):
            captured = state.get_piece_at(to_square)
            flags = MoveFlags.CAPTURE if captured != Piece.EMPTY else MoveFlags.QUIET
            yield Move(from_square, to_square, piece, captured, flags=flags)


def generate_king_moves(state: GameState) -> Iterator[Move]:
    """Generate all king moves for the side to move."""
    if state.side_to_move == Color.WHITE:
        king = state.bitboards[Piece.WHITE_KING]
        friendly_pieces = state.white_pieces
        piece = Piece.WHITE_KING
    else:
        king = state.bitboards[Piece.BLACK_KING]
        friendly_pieces = state.black_pieces
        piece = Piece.BLACK_KING

    if king == 0:
        return

    from_square = get_lsb(king)
    attacks = KING_ATTACKS[from_square] & ~friendly_pieces
    
    for to_square in iterate_bits(attacks):
        captured = state.get_piece_at(to_square)
        flags = MoveFlags.CAPTURE if captured != Piece.EMPTY else MoveFlags.QUIET
        yield Move(from_square, to_square, piece, captured, flags=flags)


def generate_sliding_moves(state: GameState, piece_type: PieceType) -> Iterator[Move]:
    """Generate moves for sliding pieces (bishop, rook, queen)."""
    if state.side_to_move == Color.WHITE:
        piece_offset = 0
        friendly_pieces = state.white_pieces
        enemy_pieces = state.black_pieces
    else:
        piece_offset = 6
        friendly_pieces = state.black_pieces
        enemy_pieces = state.white_pieces

    piece = Piece(piece_offset + piece_type)
    pieces = state.bitboards[piece]

    # Determine which directions to use
    if piece_type == PieceType.BISHOP:
        directions = [(9, 'ne'), (7, 'nw'), (-7, 'se'), (-9, 'sw')]
    elif piece_type == PieceType.ROOK:
        directions = [(8, 'n'), (-8, 's'), (1, 'e'), (-1, 'w')]
    else:  # QUEEN
        directions = [(8, 'n'), (-8, 's'), (1, 'e'), (-1, 'w'),
                     (9, 'ne'), (7, 'nw'), (-7, 'se'), (-9, 'sw')]

    for from_square in iterate_bits(pieces):
        for direction, dir_name in directions:
            current_sq = from_square
            
            while True:
                # Calculate next square based on direction
                if direction == 8:  # North
                    if current_sq >= 56:
                        break
                    current_sq += 8
                elif direction == -8:  # South
                    if current_sq < 8:
                        break
                    current_sq -= 8
                elif direction == 1:  # East
                    if current_sq % 8 == 7:
                        break
                    current_sq += 1
                elif direction == -1:  # West
                    if current_sq % 8 == 0:
                        break
                    current_sq -= 1
                elif direction == 9:  # NE
                    if current_sq % 8 == 7 or current_sq >= 56:
                        break
                    current_sq += 9
                elif direction == 7:  # NW
                    if current_sq % 8 == 0 or current_sq >= 56:
                        break
                    current_sq += 7
                elif direction == -7:  # SE
                    if current_sq % 8 == 7 or current_sq < 8:
                        break
                    current_sq -= 7
                elif direction == -9:  # SW
                    if current_sq % 8 == 0 or current_sq < 8:
                        break
                    current_sq -= 9
                
                if current_sq < 0 or current_sq > 63:
                    break
                
                # Check what's on this square
                if get_bit(friendly_pieces, current_sq):
                    break  # Can't capture friendly
                
                captured = state.get_piece_at(current_sq)
                flags = MoveFlags.CAPTURE if captured != Piece.EMPTY else MoveFlags.QUIET
                yield Move(from_square, current_sq, piece, captured, flags=flags)
                
                if get_bit(enemy_pieces, current_sq):
                    break  # Can't move past enemy piece


def generate_castling_moves(state: GameState) -> Iterator[Move]:
    """Generate castling moves if legal."""
    if is_in_check(state, state.side_to_move):
        return  # Can't castle out of check

    if state.side_to_move == Color.WHITE:
        # Check white has king on e1
        if not get_bit(state.bitboards[Piece.WHITE_KING], Square.E1):
            return
            
        # White kingside
        if (state.castling_rights & CastlingRights.WHITE_KINGSIDE and
            not get_bit(state.all_pieces, Square.F1) and
            not get_bit(state.all_pieces, Square.G1) and
            get_bit(state.bitboards[Piece.WHITE_ROOK], Square.H1) and
            not is_square_attacked(state, Square.F1, Color.BLACK) and
            not is_square_attacked(state, Square.G1, Color.BLACK)):
            yield Move(Square.E1, Square.G1, Piece.WHITE_KING, flags=MoveFlags.KINGSIDE_CASTLE)

        # White queenside
        if (state.castling_rights & CastlingRights.WHITE_QUEENSIDE and
            not get_bit(state.all_pieces, Square.D1) and
            not get_bit(state.all_pieces, Square.C1) and
            not get_bit(state.all_pieces, Square.B1) and
            get_bit(state.bitboards[Piece.WHITE_ROOK], Square.A1) and
            not is_square_attacked(state, Square.D1, Color.BLACK) and
            not is_square_attacked(state, Square.C1, Color.BLACK)):
            yield Move(Square.E1, Square.C1, Piece.WHITE_KING, flags=MoveFlags.QUEENSIDE_CASTLE)

    else:  # BLACK
        # Check black has king on e8
        if not get_bit(state.bitboards[Piece.BLACK_KING], Square.E8):
            return
            
        # Black kingside
        if (state.castling_rights & CastlingRights.BLACK_KINGSIDE and
            not get_bit(state.all_pieces, Square.F8) and
            not get_bit(state.all_pieces, Square.G8) and
            get_bit(state.bitboards[Piece.BLACK_ROOK], Square.H8) and
            not is_square_attacked(state, Square.F8, Color.WHITE) and
            not is_square_attacked(state, Square.G8, Color.WHITE)):
            yield Move(Square.E8, Square.G8, Piece.BLACK_KING, flags=MoveFlags.KINGSIDE_CASTLE)

        # Black queenside
        if (state.castling_rights & CastlingRights.BLACK_QUEENSIDE and
            not get_bit(state.all_pieces, Square.D8) and
            not get_bit(state.all_pieces, Square.C8) and
            not get_bit(state.all_pieces, Square.B8) and
            get_bit(state.bitboards[Piece.BLACK_ROOK], Square.A8) and
            not is_square_attacked(state, Square.D8, Color.WHITE) and
            not is_square_attacked(state, Square.C8, Color.WHITE)):
            yield Move(Square.E8, Square.C8, Piece.BLACK_KING, flags=MoveFlags.QUEENSIDE_CASTLE)


def generate_pseudo_legal_moves(state: GameState) -> Iterator[Move]:
    """Generate all pseudo-legal moves (may leave king in check)."""
    yield from generate_pawn_moves(state)
    yield from generate_knight_moves(state)
    yield from generate_sliding_moves(state, PieceType.BISHOP)
    yield from generate_sliding_moves(state, PieceType.ROOK)
    yield from generate_sliding_moves(state, PieceType.QUEEN)
    yield from generate_king_moves(state)
    yield from generate_castling_moves(state)


def generate_legal_moves(state: GameState) -> list[Move]:
    """Generate all legal moves for the current position."""
    legal_moves = []
    
    for move in generate_pseudo_legal_moves(state):
        # Make move
        undo = make_move(state, move)
        
        # Check if king is left in check
        opponent_color = Color.BLACK if state.side_to_move == Color.WHITE else Color.WHITE
        if not is_in_check(state, opponent_color):
            legal_moves.append(move)
        
        # Unmake move
        unmake_move(state, undo)
    
    return legal_moves


def is_checkmate(state: GameState) -> bool:
    """Check if the current position is checkmate."""
    # Must be in check
    if not is_in_check(state, state.side_to_move):
        return False
    
    # And have no legal moves
    return len(generate_legal_moves(state)) == 0


def is_stalemate(state: GameState) -> bool:
    """Check if the current position is stalemate."""
    # Must NOT be in check
    if is_in_check(state, state.side_to_move):
        return False
    
    # And have no legal moves
    return len(generate_legal_moves(state)) == 0


def perft(state: GameState, depth: int) -> int:
    """Count leaf nodes at given depth (for testing move generation)."""
    if depth == 0:
        return 1
    
    count = 0
    for move in generate_legal_moves(state):
        undo = make_move(state, move)
        count += perft(state, depth - 1)
        unmake_move(state, undo)
    
    return count