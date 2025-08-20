"""Pydantic models for API requests and responses."""

from typing import Optional, List, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field, field_validator


class Color(str, Enum):
    """Chess piece color."""
    WHITE = "white"
    BLACK = "black"


class GameStatus(str, Enum):
    """Game status."""
    IN_PROGRESS = "in_progress"
    CHECKMATE = "checkmate"
    STALEMATE = "stalemate"
    DRAW = "draw"
    RESIGNED = "resigned"


class MoveRequest(BaseModel):
    """Request to make a move."""
    move: str = Field(..., description="Move in UCI format (e.g., 'e2e4')")
    
    @field_validator('move')
    @classmethod
    def validate_move_format(cls, v):
        """Validate move format."""
        if not v or len(v) < 4 or len(v) > 5:
            raise ValueError("Move must be in UCI format (e.g., 'e2e4', 'e7e8q')")
        
        # Check basic format
        if not v[0] in 'abcdefgh':
            raise ValueError("Invalid from file")
        if not v[1] in '12345678':
            raise ValueError("Invalid from rank")
        if not v[2] in 'abcdefgh':
            raise ValueError("Invalid to file")
        if not v[3] in '12345678':
            raise ValueError("Invalid to rank")
        
        # Check promotion if present
        if len(v) == 5 and v[4] not in 'qrbn':
            raise ValueError("Invalid promotion piece")
            
        return v


class EngineSettings(BaseModel):
    """Engine configuration settings."""
    depth: Optional[int] = Field(None, ge=1, le=20, description="Search depth")
    time_ms: Optional[int] = Field(None, ge=100, le=60000, description="Time limit in milliseconds")
    skill_level: Optional[int] = Field(10, ge=1, le=20, description="Skill level (1-20)")


class NewGameRequest(BaseModel):
    """Request to create a new game."""
    fen: Optional[str] = Field(None, description="Starting FEN position")
    time_control: Optional[Dict[str, int]] = Field(None, description="Time control settings")
    player_color: Optional[Color] = Field(Color.WHITE, description="Human player color")
    engine_settings: Optional[EngineSettings] = Field(default_factory=EngineSettings)


class GameState(BaseModel):
    """Game state representation."""
    game_id: str
    fen: str
    pgn: str
    moves: List[str]
    status: GameStatus
    turn: Color
    in_check: bool
    legal_moves: List[str]
    last_move: Optional[str] = None
    captured_pieces: Dict[str, List[str]] = Field(default_factory=lambda: {"white": [], "black": []})
    time_left: Optional[Dict[str, int]] = None
    evaluation: Optional[float] = None


class MoveResponse(BaseModel):
    """Response after making a move."""
    success: bool
    game_state: Optional[GameState] = None
    error: Optional[str] = None
    engine_move: Optional[str] = None


class AnalysisRequest(BaseModel):
    """Request for position analysis."""
    fen: str = Field(..., description="FEN position to analyze")
    depth: Optional[int] = Field(10, ge=1, le=20, description="Analysis depth")
    multipv: Optional[int] = Field(1, ge=1, le=5, description="Number of best lines to return")


class AnalysisLine(BaseModel):
    """Single analysis line."""
    score: float = Field(..., description="Evaluation in pawns")
    mate: Optional[int] = Field(None, description="Mate in N moves (if applicable)")
    pv: List[str] = Field(..., description="Principal variation")
    depth: int = Field(..., description="Search depth reached")
    nodes: int = Field(..., description="Nodes searched")


class AnalysisResponse(BaseModel):
    """Position analysis response."""
    fen: str
    lines: List[AnalysisLine]
    is_check: bool
    is_checkmate: bool
    is_stalemate: bool
    legal_moves: List[str]


class PerftRequest(BaseModel):
    """Request for perft calculation."""
    fen: Optional[str] = Field(None, description="FEN position (default: initial position)")
    depth: int = Field(..., ge=1, le=6, description="Perft depth")


class PerftResponse(BaseModel):
    """Perft calculation response."""
    fen: str
    depth: int
    nodes: int
    time_ms: int
    nps: int = Field(..., description="Nodes per second")
    breakdown: Optional[Dict[str, int]] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    service: str
    version: str
    engines: Optional[Dict[str, int]] = None


class WebSocketMessage(BaseModel):
    """WebSocket message format."""
    type: str = Field(..., description="Message type")
    data: Dict[str, Any] = Field(..., description="Message data")
    
    
class WebSocketCommand(BaseModel):
    """WebSocket command from client."""
    command: str = Field(..., description="Command type")
    game_id: Optional[str] = None
    data: Optional[Dict[str, Any]] = None