"""Position evaluation function for chess engine."""

from typing import Final

from engine.bitboards import count_bits, get_bit, iterate_bits
from engine.constants import (
    Color,
    FILE_A_BB,
    FILE_H_BB,
    MATERIAL_VALUES,
    Piece,
    PieceType,
    RANK_2_BB,
    RANK_7_BB,
)
from engine.movegen import generate_legal_moves, is_in_check
from engine.state import GameState

# Piece-square tables (from white's perspective, rank 8 at top)
# Values are in centipawns
PAWN_PST: Final[list[int]] = [
     0,  0,  0,  0,  0,  0,  0,  0,
    50, 50, 50, 50, 50, 50, 50, 50,
    10, 10, 20, 30, 30, 20, 10, 10,
     5,  5, 10, 25, 25, 10,  5,  5,
     0,  0,  0, 20, 20,  0,  0,  0,
     5, -5,-10,  0,  0,-10, -5,  5,
     5, 10, 10,-20,-20, 10, 10,  5,
     0,  0,  0,  0,  0,  0,  0,  0
]

KNIGHT_PST: Final[list[int]] = [
    -50,-40,-30,-30,-30,-30,-40,-50,
    -40,-20,  0,  0,  0,  0,-20,-40,
    -30,  0, 10, 15, 15, 10,  0,-30,
    -30,  5, 15, 20, 20, 15,  5,-30,
    -30,  0, 15, 20, 20, 15,  0,-30,
    -30,  5, 10, 15, 15, 10,  5,-30,
    -40,-20,  0,  5,  5,  0,-20,-40,
    -50,-40,-30,-30,-30,-30,-40,-50,
]

BISHOP_PST: Final[list[int]] = [
    -20,-10,-10,-10,-10,-10,-10,-20,
    -10,  0,  0,  0,  0,  0,  0,-10,
    -10,  0,  5, 10, 10,  5,  0,-10,
    -10,  5,  5, 10, 10,  5,  5,-10,
    -10,  0, 10, 10, 10, 10,  0,-10,
    -10, 10, 10, 10, 10, 10, 10,-10,
    -10,  5,  0,  0,  0,  0,  5,-10,
    -20,-10,-10,-10,-10,-10,-10,-20,
]

ROOK_PST: Final[list[int]] = [
     0,  0,  0,  0,  0,  0,  0,  0,
     5, 10, 10, 10, 10, 10, 10,  5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
     0,  0,  0,  5,  5,  0,  0,  0
]

QUEEN_PST: Final[list[int]] = [
    -20,-10,-10, -5, -5,-10,-10,-20,
    -10,  0,  0,  0,  0,  0,  0,-10,
    -10,  0,  5,  5,  5,  5,  0,-10,
     -5,  0,  5,  5,  5,  5,  0, -5,
      0,  0,  5,  5,  5,  5,  0, -5,
    -10,  5,  5,  5,  5,  5,  0,-10,
    -10,  0,  5,  0,  0,  0,  0,-10,
    -20,-10,-10, -5, -5,-10,-10,-20
]

KING_MIDDLE_PST: Final[list[int]] = [
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -20,-30,-30,-40,-40,-30,-30,-20,
    -10,-20,-20,-20,-20,-20,-20,-10,
     20, 20,  0,  0,  0,  0, 20, 20,
     20, 30, 10,  0,  0, 10, 30, 20
]

KING_END_PST: Final[list[int]] = [
    -50,-40,-30,-20,-20,-30,-40,-50,
    -30,-20,-10,  0,  0,-10,-20,-30,
    -30,-10, 20, 30, 30, 20,-10,-30,
    -30,-10, 30, 40, 40, 30,-10,-30,
    -30,-10, 30, 40, 40, 30,-10,-30,
    -30,-10, 20, 30, 30, 20,-10,-30,
    -30,-30,  0,  0,  0,  0,-30,-30,
    -50,-30,-30,-30,-30,-30,-30,-50
]

# Piece-square table mappings
PST: Final[dict[PieceType, list[int]]] = {
    PieceType.PAWN: PAWN_PST,
    PieceType.KNIGHT: KNIGHT_PST,
    PieceType.BISHOP: BISHOP_PST,
    PieceType.ROOK: ROOK_PST,
    PieceType.QUEEN: QUEEN_PST,
    PieceType.KING: KING_MIDDLE_PST,
}


def flip_square(square: int) -> int:
    """Flip square for black pieces (mirror vertically)."""
    return square ^ 56


def get_game_phase(state: GameState) -> float:
    """Determine game phase (0.0 = opening/middle, 1.0 = endgame)."""
    # Count material (excluding pawns and kings)
    total_material = 0
    
    # Queens
    total_material += count_bits(state.bitboards[Piece.WHITE_QUEEN]) * 9
    total_material += count_bits(state.bitboards[Piece.BLACK_QUEEN]) * 9
    
    # Rooks
    total_material += count_bits(state.bitboards[Piece.WHITE_ROOK]) * 5
    total_material += count_bits(state.bitboards[Piece.BLACK_ROOK]) * 5
    
    # Bishops and Knights
    total_material += count_bits(state.bitboards[Piece.WHITE_BISHOP]) * 3
    total_material += count_bits(state.bitboards[Piece.BLACK_BISHOP]) * 3
    total_material += count_bits(state.bitboards[Piece.WHITE_KNIGHT]) * 3
    total_material += count_bits(state.bitboards[Piece.BLACK_KNIGHT]) * 3
    
    # Maximum material (both sides): 2Q + 4R + 4B + 4N = 18 + 20 + 12 + 12 = 62
    # Consider endgame when material < 15 (roughly 1Q + 1R + 1 minor)
    if total_material >= 30:
        return 0.0  # Opening/Middle game
    elif total_material <= 15:
        return 1.0  # Endgame
    else:
        # Linear interpolation
        return 1.0 - (total_material - 15) / 15.0


def evaluate_material(state: GameState) -> int:
    """Evaluate material balance."""
    score = 0
    
    # White pieces
    score += count_bits(state.bitboards[Piece.WHITE_PAWN]) * MATERIAL_VALUES[PieceType.PAWN]
    score += count_bits(state.bitboards[Piece.WHITE_KNIGHT]) * MATERIAL_VALUES[PieceType.KNIGHT]
    score += count_bits(state.bitboards[Piece.WHITE_BISHOP]) * MATERIAL_VALUES[PieceType.BISHOP]
    score += count_bits(state.bitboards[Piece.WHITE_ROOK]) * MATERIAL_VALUES[PieceType.ROOK]
    score += count_bits(state.bitboards[Piece.WHITE_QUEEN]) * MATERIAL_VALUES[PieceType.QUEEN]
    
    # Black pieces
    score -= count_bits(state.bitboards[Piece.BLACK_PAWN]) * MATERIAL_VALUES[PieceType.PAWN]
    score -= count_bits(state.bitboards[Piece.BLACK_KNIGHT]) * MATERIAL_VALUES[PieceType.KNIGHT]
    score -= count_bits(state.bitboards[Piece.BLACK_BISHOP]) * MATERIAL_VALUES[PieceType.BISHOP]
    score -= count_bits(state.bitboards[Piece.BLACK_ROOK]) * MATERIAL_VALUES[PieceType.ROOK]
    score -= count_bits(state.bitboards[Piece.BLACK_QUEEN]) * MATERIAL_VALUES[PieceType.QUEEN]
    
    return score


def evaluate_piece_squares(state: GameState, endgame_weight: float) -> int:
    """Evaluate piece positioning using piece-square tables."""
    score = 0
    
    # White pieces
    for piece_type in range(6):
        piece = Piece(piece_type)
        bitboard = state.bitboards[piece]
        
        if piece_type == PieceType.KING:
            # Interpolate between middle game and endgame king tables
            for square in iterate_bits(bitboard):
                middle_score = KING_MIDDLE_PST[square]
                end_score = KING_END_PST[square]
                score += int(middle_score * (1 - endgame_weight) + end_score * endgame_weight)
        else:
            pst = PST[PieceType(piece_type)]
            for square in iterate_bits(bitboard):
                score += pst[square]
    
    # Black pieces
    for piece_type in range(6):
        piece = Piece(piece_type + 6)
        bitboard = state.bitboards[piece]
        
        if piece_type == PieceType.KING:
            # Interpolate between middle game and endgame king tables
            for square in iterate_bits(bitboard):
                flipped = flip_square(square)
                middle_score = KING_MIDDLE_PST[flipped]
                end_score = KING_END_PST[flipped]
                score -= int(middle_score * (1 - endgame_weight) + end_score * endgame_weight)
        else:
            pst = PST[PieceType(piece_type)]
            for square in iterate_bits(bitboard):
                score -= pst[flip_square(square)]
    
    return score


def evaluate_pawn_structure(state: GameState) -> int:
    """Evaluate pawn structure."""
    score = 0
    
    white_pawns = state.bitboards[Piece.WHITE_PAWN]
    black_pawns = state.bitboards[Piece.BLACK_PAWN]
    
    # Doubled pawns penalty
    for file_mask in [FILE_A_BB, FILE_A_BB << 1, FILE_A_BB << 2, FILE_A_BB << 3,
                      FILE_A_BB << 4, FILE_A_BB << 5, FILE_A_BB << 6, FILE_H_BB]:
        white_on_file = count_bits(white_pawns & file_mask)
        black_on_file = count_bits(black_pawns & file_mask)
        
        if white_on_file > 1:
            score -= 10 * (white_on_file - 1)  # Penalty for doubled pawns
        if black_on_file > 1:
            score += 10 * (black_on_file - 1)
    
    # Isolated pawns penalty
    for file in range(8):
        file_mask = FILE_A_BB << file
        
        # Check for white isolated pawns
        if white_pawns & file_mask:
            # Check adjacent files
            adjacent = 0
            if file > 0:
                adjacent |= FILE_A_BB << (file - 1)
            if file < 7:
                adjacent |= FILE_A_BB << (file + 1)
            
            if not (white_pawns & adjacent):
                score -= 15  # Isolated pawn penalty
        
        # Check for black isolated pawns
        if black_pawns & file_mask:
            # Check adjacent files
            adjacent = 0
            if file > 0:
                adjacent |= FILE_A_BB << (file - 1)
            if file < 7:
                adjacent |= FILE_A_BB << (file + 1)
            
            if not (black_pawns & adjacent):
                score += 15  # Isolated pawn penalty for black
    
    # Passed pawns bonus
    for square in iterate_bits(white_pawns):
        rank = square // 8
        file = square % 8
        
        # Check if pawn is passed (no enemy pawns in front or on adjacent files)
        passed_mask = 0
        for r in range(rank + 1, 8):
            passed_mask |= 1 << (r * 8 + file)
            if file > 0:
                passed_mask |= 1 << (r * 8 + file - 1)
            if file < 7:
                passed_mask |= 1 << (r * 8 + file + 1)
        
        if not (black_pawns & passed_mask):
            score += 20 + (rank - 1) * 10  # Bonus increases as pawn advances
    
    for square in iterate_bits(black_pawns):
        rank = square // 8
        file = square % 8
        
        # Check if pawn is passed
        passed_mask = 0
        for r in range(rank - 1, -1, -1):
            passed_mask |= 1 << (r * 8 + file)
            if file > 0:
                passed_mask |= 1 << (r * 8 + file - 1)
            if file < 7:
                passed_mask |= 1 << (r * 8 + file + 1)
        
        if not (white_pawns & passed_mask):
            score -= 20 + (6 - rank) * 10  # Bonus for black passed pawns
    
    return score


def evaluate_king_safety(state: GameState) -> int:
    """Evaluate king safety."""
    score = 0
    
    # Find kings
    white_king_bb = state.bitboards[Piece.WHITE_KING]
    black_king_bb = state.bitboards[Piece.BLACK_KING]
    
    if white_king_bb:
        white_king_sq = (white_king_bb & -white_king_bb).bit_length() - 1
        
        # Pawn shield bonus for white
        if white_king_sq < 8:  # King on first rank
            # Check for pawns in front
            shield_squares = []
            if white_king_sq % 8 > 0:
                shield_squares.append(white_king_sq + 7)  # NW
            shield_squares.append(white_king_sq + 8)  # N
            if white_king_sq % 8 < 7:
                shield_squares.append(white_king_sq + 9)  # NE
            
            for sq in shield_squares:
                if sq < 64 and get_bit(state.bitboards[Piece.WHITE_PAWN], sq):
                    score += 10  # Pawn shield bonus
    
    if black_king_bb:
        black_king_sq = (black_king_bb & -black_king_bb).bit_length() - 1
        
        # Pawn shield bonus for black
        if black_king_sq >= 56:  # King on eighth rank
            # Check for pawns in front
            shield_squares = []
            if black_king_sq % 8 > 0:
                shield_squares.append(black_king_sq - 9)  # SW
            shield_squares.append(black_king_sq - 8)  # S
            if black_king_sq % 8 < 7:
                shield_squares.append(black_king_sq - 7)  # SE
            
            for sq in shield_squares:
                if sq >= 0 and get_bit(state.bitboards[Piece.BLACK_PAWN], sq):
                    score -= 10  # Pawn shield bonus for black
    
    # Castling rights bonus
    from engine.constants import CastlingRights
    if state.castling_rights & CastlingRights.WHITE_BOTH:
        score += 20  # Bonus for having castling rights
    if state.castling_rights & CastlingRights.BLACK_BOTH:
        score -= 20
    
    return score


def evaluate_mobility(state: GameState) -> int:
    """Evaluate piece mobility (simplified)."""
    # Count legal moves as a simple mobility metric
    white_moves = len(generate_legal_moves(state)) if state.side_to_move == Color.WHITE else 0
    
    # Switch side to count opponent moves
    state.side_to_move = Color.BLACK if state.side_to_move == Color.WHITE else Color.WHITE
    black_moves = len(generate_legal_moves(state)) if state.side_to_move == Color.BLACK else 0
    state.side_to_move = Color.BLACK if state.side_to_move == Color.WHITE else Color.WHITE  # Restore
    
    return (white_moves - black_moves) * 2


def is_insufficient_material(state: GameState) -> bool:
    """Check if position has insufficient material to checkmate."""
    # Count pieces
    white_pieces = count_bits(state.white_pieces)
    black_pieces = count_bits(state.black_pieces)
    
    # King vs King
    if white_pieces == 1 and black_pieces == 1:
        return True
    
    # King and minor piece vs King
    if white_pieces == 2 and black_pieces == 1:
        if state.bitboards[Piece.WHITE_KNIGHT] or state.bitboards[Piece.WHITE_BISHOP]:
            return True
    if black_pieces == 2 and white_pieces == 1:
        if state.bitboards[Piece.BLACK_KNIGHT] or state.bitboards[Piece.BLACK_BISHOP]:
            return True
    
    # King and two knights vs King (technically can't force mate)
    if white_pieces == 3 and black_pieces == 1:
        if count_bits(state.bitboards[Piece.WHITE_KNIGHT]) == 2:
            return True
    if black_pieces == 3 and white_pieces == 1:
        if count_bits(state.bitboards[Piece.BLACK_KNIGHT]) == 2:
            return True
    
    return False


def evaluate(state: GameState) -> int:
    """
    Evaluate the position from white's perspective.
    
    Returns:
        Score in centipawns (positive = white advantage, negative = black advantage)
    """
    # Check for checkmate or stalemate
    moves = generate_legal_moves(state)
    if not moves:
        if is_in_check(state, state.side_to_move):
            # Checkmate
            return -30000 if state.side_to_move == Color.WHITE else 30000
        else:
            # Stalemate
            return 0
    
    # Check for insufficient material
    if is_insufficient_material(state):
        return 0
    
    # Check for 50-move rule
    if state.halfmove_clock >= 100:
        return 0
    
    # Calculate game phase
    endgame_weight = get_game_phase(state)
    
    # Evaluate components
    score = 0
    score += evaluate_material(state)
    score += evaluate_piece_squares(state, endgame_weight)
    score += evaluate_pawn_structure(state)
    score += evaluate_king_safety(state)
    
    # Mobility evaluation is expensive, only use in non-quiet positions
    # score += evaluate_mobility(state)
    
    # Small bonus for side to move
    if state.side_to_move == Color.WHITE:
        score += 10
    else:
        score -= 10
    
    return score