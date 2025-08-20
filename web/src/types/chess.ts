/**
 * Chess game types
 */

export type Color = 'white' | 'black';
export type GameStatus = 'in_progress' | 'checkmate' | 'stalemate' | 'draw' | 'resigned';

export interface GameState {
  game_id: string;
  fen: string;
  pgn: string;
  moves: string[];
  status: GameStatus;
  turn: Color;
  in_check: boolean;
  legal_moves: string[];
  last_move?: string;
  captured_pieces?: {
    white: string[];
    black: string[];
  };
  time_left?: {
    white: number;
    black: number;
  };
  evaluation?: number;
}

export interface MoveResponse {
  success: boolean;
  game_state?: GameState;
  error?: string;
  engine_move?: string;
}

export interface NewGameRequest {
  fen?: string;
  time_control?: {
    time: number;
    increment: number;
  };
  player_color?: Color;
  engine_settings?: {
    depth?: number;
    time_ms?: number;
    skill_level?: number;
  };
}

export interface AnalysisLine {
  score: number;
  mate?: number;
  pv: string[];
  depth: number;
  nodes: number;
}

export interface AnalysisResponse {
  fen: string;
  lines: AnalysisLine[];
  is_check: boolean;
  is_checkmate: boolean;
  is_stalemate: boolean;
  legal_moves: string[];
}