/**
 * API client for chess engine backend
 */

import axios from 'axios';
import { 
  GameState, 
  MoveResponse, 
  NewGameRequest, 
  AnalysisResponse 
} from '@/types/chess';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Game Management API
 */
export const gameApi = {
  // Create a new game
  createGame: async (request: NewGameRequest = {}): Promise<GameState> => {
    console.log('API: Creating game with request:', request);
    try {
      const response = await api.post('/api/game/new', request);
      console.log('API: Game created successfully:', response.data);
      return response.data;
    } catch (error) {
      console.error('API: Failed to create game:', error);
      throw error;
    }
  },

  // Get game state
  getGame: async (gameId: string): Promise<GameState> => {
    const response = await api.get(`/api/game/${gameId}`);
    return response.data;
  },

  // Make a move
  makeMove: async (gameId: string, move: string): Promise<MoveResponse> => {
    console.log('API: Making move:', gameId, move);
    try {
      const response = await api.post(`/api/game/${gameId}/move`, { move });
      console.log('API: Move response:', response.data);
      return response.data;
    } catch (error) {
      console.error('API: Failed to make move:', error);
      throw error;
    }
  },

  // Delete a game
  deleteGame: async (gameId: string): Promise<void> => {
    await api.delete(`/api/game/${gameId}`);
  },

  // Resign from a game
  resignGame: async (gameId: string): Promise<void> => {
    await api.post(`/api/game/${gameId}/resign`);
  },
  
  // Get engine move
  getEngineMove: async (gameId: string): Promise<any> => {
    console.log('API: Getting engine move:', gameId);
    try {
      const response = await api.post(`/api/game/${gameId}/engine-move`);
      console.log('API: Engine move response:', response.data);
      return response.data;
    } catch (error) {
      console.error('API: Failed to get engine move:', error);
      throw error;
    }
  },
};

/**
 * Analysis API
 */
export const analysisApi = {
  // Analyze a position
  analyzePosition: async (
    fen: string,
    depth: number = 10
  ): Promise<AnalysisResponse> => {
    const response = await api.post('/api/analysis/position', { fen, depth });
    return response.data;
  },

  // Get static evaluation
  evaluatePosition: async (fen: string): Promise<{ evaluation: number }> => {
    const encodedFen = fen.replace(/\//g, '_');
    const response = await api.get(`/api/analysis/evaluate/${encodedFen}`);
    return response.data;
  },

  // Calculate perft
  calculatePerft: async (
    fen?: string,
    depth: number = 1
  ): Promise<{
    nodes: number;
    time_ms: number;
    nps: number;
    breakdown?: Record<string, number>;
  }> => {
    const response = await api.post('/api/analysis/perft', { fen, depth });
    return response.data;
  },
};

/**
 * WebSocket connection for real-time updates
 */
export class GameWebSocket {
  private ws: WebSocket | null = null;
  private gameId: string;
  private onMessage: (data: any) => void;
  private onError?: (error: Event) => void;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;

  constructor(
    gameId: string,
    onMessage: (data: any) => void,
    onError?: (error: Event) => void
  ) {
    this.gameId = gameId;
    this.onMessage = onMessage;
    this.onError = onError;
  }

  connect(): void {
    const wsUrl = API_BASE_URL.replace('http', 'ws');
    this.ws = new WebSocket(`${wsUrl}/ws/game/${this.gameId}`);

    this.ws.onopen = () => {
      console.log('WebSocket connected');
      this.reconnectAttempts = 0;
    };

    this.ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        this.onMessage(data);
      } catch (error) {
        console.error('Failed to parse WebSocket message:', error);
      }
    };

    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      if (this.onError) {
        this.onError(error);
      }
    };

    this.ws.onclose = () => {
      console.log('WebSocket disconnected');
      this.attemptReconnect();
    };
  }

  private attemptReconnect(): void {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      console.log(`Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`);
      setTimeout(() => this.connect(), 2000 * this.reconnectAttempts);
    }
  }

  sendMove(move: string): void {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(
        JSON.stringify({
          command: 'move',
          data: { move },
        })
      );
    }
  }

  requestHint(): void {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(
        JSON.stringify({
          command: 'request_hint',
        })
      );
    }
  }

  disconnect(): void {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }
}