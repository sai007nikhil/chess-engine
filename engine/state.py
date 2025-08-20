"""Chess game state representation."""

from dataclasses import dataclass, field
from typing import Optional

from engine.bitboards import clear_bit, get_bit, set_bit
from engine.constants import (
    CastlingRights,
    Color,
    File,
    INITIAL_FEN,
    Piece,
    PieceType,
    Rank,
    Square,
    algebraic_to_square,
    square_to_algebraic,
)
from engine.zobrist import compute_hash


@dataclass
class GameState:
    """Chess game state using bitboard representation."""

    # Bitboards for each piece type (12 total: 6 pieces × 2 colors)
    bitboards: list[int] = field(default_factory=lambda: [0] * 12)

    # Aggregate bitboards
    white_pieces: int = 0
    black_pieces: int = 0
    all_pieces: int = 0

    # Game state
    side_to_move: Color = Color.WHITE
    castling_rights: int = CastlingRights.ALL
    en_passant_square: int = -1  # -1 means no en passant
    halfmove_clock: int = 0
    fullmove_number: int = 1

    # Zobrist hash
    hash_value: int = 0

    def __post_init__(self) -> None:
        """Initialize aggregate bitboards and hash if needed."""
        if any(self.bitboards):
            self._update_aggregates()
            self.hash_value = self._compute_hash()

    def _update_aggregates(self) -> None:
        """Update aggregate bitboards from piece bitboards."""
        self.white_pieces = 0
        self.black_pieces = 0

        # White pieces (0-5)
        for i in range(6):
            self.white_pieces |= self.bitboards[i]

        # Black pieces (6-11)
        for i in range(6, 12):
            self.black_pieces |= self.bitboards[i]

        self.all_pieces = self.white_pieces | self.black_pieces

    def _compute_hash(self) -> int:
        """Compute Zobrist hash for current position."""
        return compute_hash(
            self.bitboards,
            self.side_to_move,
            self.castling_rights,
            self.en_passant_square,
        )

    def get_piece_at(self, square: int) -> Piece:
        """Get the piece at a given square."""
        if not get_bit(self.all_pieces, square):
            return Piece.EMPTY

        for piece in range(12):
            if get_bit(self.bitboards[piece], square):
                return Piece(piece)

        return Piece.EMPTY

    def set_piece_at(self, square: int, piece: Piece) -> None:
        """Set a piece at a given square."""
        # Clear any existing piece
        self.clear_square(square)

        if piece != Piece.EMPTY:
            self.bitboards[piece] = set_bit(self.bitboards[piece], square)
            self._update_aggregates()

    def clear_square(self, square: int) -> None:
        """Clear a square of any piece."""
        for piece in range(12):
            self.bitboards[piece] = clear_bit(self.bitboards[piece], square)
        self._update_aggregates()

    def from_fen(self, fen: str) -> None:
        """Load position from FEN string."""
        parts = fen.strip().split()
        if len(parts) != 6:
            raise ValueError(f"Invalid FEN: {fen}")

        # Clear all bitboards
        self.bitboards = [0] * 12
        self.white_pieces = 0
        self.black_pieces = 0
        self.all_pieces = 0

        # Parse piece placement
        board_part = parts[0]
        rank = 7
        file = 0

        for char in board_part:
            if char == '/':
                rank -= 1
                file = 0
            elif char.isdigit():
                file += int(char)
            else:
                square = rank * 8 + file
                piece = self._char_to_piece(char)
                if piece != Piece.EMPTY:
                    self.bitboards[piece] = set_bit(self.bitboards[piece], square)
                file += 1

        # Parse side to move
        self.side_to_move = Color.WHITE if parts[1] == 'w' else Color.BLACK

        # Parse castling rights
        self.castling_rights = 0
        if parts[2] != '-':
            if 'K' in parts[2]:
                self.castling_rights |= CastlingRights.WHITE_KINGSIDE
            if 'Q' in parts[2]:
                self.castling_rights |= CastlingRights.WHITE_QUEENSIDE
            if 'k' in parts[2]:
                self.castling_rights |= CastlingRights.BLACK_KINGSIDE
            if 'q' in parts[2]:
                self.castling_rights |= CastlingRights.BLACK_QUEENSIDE

        # Parse en passant square
        if parts[3] == '-':
            self.en_passant_square = -1
        else:
            self.en_passant_square = algebraic_to_square(parts[3])

        # Parse halfmove clock and fullmove number
        self.halfmove_clock = int(parts[4])
        self.fullmove_number = int(parts[5])

        # Update aggregates and hash
        self._update_aggregates()
        self.hash_value = self._compute_hash()

    def to_fen(self) -> str:
        """Convert position to FEN string."""
        # Build piece placement
        fen_parts = []
        for rank in range(7, -1, -1):
            empty_count = 0
            rank_str = ""
            for file in range(8):
                square = rank * 8 + file
                piece = self.get_piece_at(square)
                if piece == Piece.EMPTY:
                    empty_count += 1
                else:
                    if empty_count > 0:
                        rank_str += str(empty_count)
                        empty_count = 0
                    rank_str += self._piece_to_char(piece)
            if empty_count > 0:
                rank_str += str(empty_count)
            fen_parts.append(rank_str)

        board_part = '/'.join(fen_parts)

        # Side to move
        side_part = 'w' if self.side_to_move == Color.WHITE else 'b'

        # Castling rights
        castling_part = ""
        if self.castling_rights & CastlingRights.WHITE_KINGSIDE:
            castling_part += 'K'
        if self.castling_rights & CastlingRights.WHITE_QUEENSIDE:
            castling_part += 'Q'
        if self.castling_rights & CastlingRights.BLACK_KINGSIDE:
            castling_part += 'k'
        if self.castling_rights & CastlingRights.BLACK_QUEENSIDE:
            castling_part += 'q'
        if not castling_part:
            castling_part = '-'

        # En passant
        ep_part = '-' if self.en_passant_square == -1 else square_to_algebraic(self.en_passant_square)

        return f"{board_part} {side_part} {castling_part} {ep_part} {self.halfmove_clock} {self.fullmove_number}"

    def _char_to_piece(self, char: str) -> Piece:
        """Convert FEN character to piece."""
        piece_map = {
            'P': Piece.WHITE_PAWN, 'N': Piece.WHITE_KNIGHT, 'B': Piece.WHITE_BISHOP,
            'R': Piece.WHITE_ROOK, 'Q': Piece.WHITE_QUEEN, 'K': Piece.WHITE_KING,
            'p': Piece.BLACK_PAWN, 'n': Piece.BLACK_KNIGHT, 'b': Piece.BLACK_BISHOP,
            'r': Piece.BLACK_ROOK, 'q': Piece.BLACK_QUEEN, 'k': Piece.BLACK_KING,
        }
        return piece_map.get(char, Piece.EMPTY)

    def _piece_to_char(self, piece: Piece) -> str:
        """Convert piece to FEN character."""
        char_map = {
            Piece.WHITE_PAWN: 'P', Piece.WHITE_KNIGHT: 'N', Piece.WHITE_BISHOP: 'B',
            Piece.WHITE_ROOK: 'R', Piece.WHITE_QUEEN: 'Q', Piece.WHITE_KING: 'K',
            Piece.BLACK_PAWN: 'p', Piece.BLACK_KNIGHT: 'n', Piece.BLACK_BISHOP: 'b',
            Piece.BLACK_ROOK: 'r', Piece.BLACK_QUEEN: 'q', Piece.BLACK_KING: 'k',
        }
        return char_map.get(piece, '')

    def copy(self) -> "GameState":
        """Create a deep copy of the game state."""
        return GameState(
            bitboards=self.bitboards.copy(),
            white_pieces=self.white_pieces,
            black_pieces=self.black_pieces,
            all_pieces=self.all_pieces,
            side_to_move=self.side_to_move,
            castling_rights=self.castling_rights,
            en_passant_square=self.en_passant_square,
            halfmove_clock=self.halfmove_clock,
            fullmove_number=self.fullmove_number,
            hash_value=self.hash_value,
        )

    def print_board(self) -> str:
        """Print the board in a human-readable format."""
        result = []
        result.append("  a b c d e f g h")
        for rank in range(7, -1, -1):
            row = [str(rank + 1)]
            for file in range(8):
                square = rank * 8 + file
                piece = self.get_piece_at(square)
                if piece == Piece.EMPTY:
                    row.append('.')
                else:
                    row.append(self._piece_to_char(piece))
            row.append(str(rank + 1))
            result.append(' '.join(row))
        result.append("  a b c d e f g h")
        return '\n'.join(result)
    
    def to_ascii(self) -> str:
        """Convert board to ASCII representation."""
        lines = []
        lines.append("  +-----------------+")
        
        for rank in range(7, -1, -1):
            line = f"{rank+1} | "
            for file in range(8):
                square = rank * 8 + file
                piece = self.get_piece_at(square)
                
                if piece == Piece.EMPTY:
                    char = '.'
                else:
                    char = self._piece_to_char(piece)
                    if not char:
                        char = '?'
                        
                line += char + " "
            line += "|"
            lines.append(line)
            
        lines.append("  +-----------------+")
        lines.append("    a b c d e f g h")
        
        return "\n".join(lines)
    
    def display(self) -> None:
        """Display the board (for compatibility)."""
        print(self.to_ascii())


def create_initial_position() -> GameState:
    """Create the initial chess position."""
    state = GameState()
    state.from_fen(INITIAL_FEN)
    return state