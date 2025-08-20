'use client';

import { useState, useCallback, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import ChessBoard from '@/components/SimpleChessBoard';
import GameInfo from '@/components/GameInfo';
import GameSettings from '@/components/GameSettings';
import { gameApi, GameWebSocket } from '@/lib/api';
import { GameState, NewGameRequest, Color } from '@/types/chess';

export default function Home() {
  const queryClient = useQueryClient();
  const [gameId, setGameId] = useState<string | null>(null);
  const [playerColor, setPlayerColor] = useState<Color>('white');
  const [ws, setWs] = useState<GameWebSocket | null>(null);
  const [evaluation, setEvaluation] = useState<number | undefined>();
  const [hint, setHint] = useState<string | null>(null);

  // Fetch game state
  const { data: gameState, isLoading } = useQuery({
    queryKey: ['game', gameId],
    queryFn: () => gameId ? gameApi.getGame(gameId) : null,
    enabled: !!gameId,
    refetchInterval: false,
  });
  
  // Log when game state changes
  useEffect(() => {
    if (gameState) {
      console.log('Game state updated:', gameState);
      console.log('Current turn:', gameState.turn, 'Player color:', playerColor);
    }
  }, [gameState, playerColor]);

  // Create new game mutation
  const createGameMutation = useMutation({
    mutationFn: (settings: NewGameRequest) => gameApi.createGame(settings),
    onSuccess: (data, variables) => {
      console.log('Game created:', data);
      console.log('Settings used:', variables);
      setGameId(data.game_id);
      // Use the player color from settings, not the turn
      const color = variables.player_color || 'white';
      console.log('Setting player color to:', color);
      setPlayerColor(color);
      queryClient.setQueryData(['game', data.game_id], data);
    },
    onError: (error) => {
      console.error('Failed to create game:', error);
    }
  });

  // Make move mutation
  const makeMoveMutation = useMutation({
    mutationFn: ({ gameId, move }: { gameId: string; move: string }) =>
      gameApi.makeMove(gameId, move),
    onSuccess: async (data, variables) => {
      console.log('=== MOVE MUTATION SUCCESS ===');
      console.log('Response data:', data);
      console.log('Variables:', variables);
      
      if (data.success && data.game_state) {
        console.log('✓ Updating game state in cache');
        console.log('New FEN:', data.game_state.fen);
        console.log('New turn:', data.game_state.turn);
        queryClient.setQueryData(['game', variables.gameId], data.game_state);
        
        // If engine should move, get the engine move
        if (data.engine_should_move) {
          console.log('→ Getting engine move...');
          try {
            const engineResponse = await gameApi.getEngineMove(variables.gameId);
            if (engineResponse.success && engineResponse.game_state) {
              console.log('✓ Engine moved:', engineResponse.engine_move);
              queryClient.setQueryData(['game', variables.gameId], engineResponse.game_state);
            }
          } catch (error) {
            console.error('Failed to get engine move:', error);
          }
        }
      } else {
        console.log('❌ Move failed:', data.error || 'Unknown error');
      }
    },
    onError: (error) => {
      console.log('❌ MOVE MUTATION ERROR:', error);
    },
  });

  // WebSocket connection - DISABLED FOR NOW TO DEBUG HTTP
  useEffect(() => {
    // Temporarily disable WebSocket to test HTTP-only
    return;
    
    if (gameId) {
      const websocket = new GameWebSocket(
        gameId,
        (message) => {
          console.log('WebSocket message:', message);
          
          if (message.type === 'game_state') {
            queryClient.setQueryData(['game', gameId], message.data);
          } else if (message.type === 'move_made') {
            queryClient.setQueryData(['game', gameId], message.data.game_state);
          } else if (message.type === 'hint') {
            setHint(message.data.move);
            setTimeout(() => setHint(null), 3000);
          }
        }
      );
      
      websocket.connect();
      setWs(websocket);
      
      return () => {
        websocket.disconnect();
      };
    }
  }, [gameId, queryClient]);

  const handleStartGame = useCallback((settings: NewGameRequest) => {
    console.log('Starting game with settings:', settings);
    setPlayerColor(settings.player_color || 'white');
    console.log('Calling createGameMutation.mutate...');
    createGameMutation.mutate(settings);
    console.log('Mutation called, isPending:', createGameMutation.isPending);
  }, [createGameMutation]);

  const handleMove = useCallback((from: string, to: string, promotion?: string) => {
    console.log('=== HANDLE MOVE DEBUG ===');
    console.log('From:', from, 'To:', to, 'Promotion:', promotion);
    console.log('Game ID:', gameId);
    console.log('Game state exists:', !!gameState);
    console.log('WebSocket exists:', !!ws);
    
    if (!gameId || !gameState) {
      console.log('❌ Move cancelled - missing gameId or gameState');
      return;
    }
    
    const move = `${from}${to}${promotion || ''}`;
    console.log('→ Formatted move:', move);
    
    if (ws) {
      console.log('→ Using WebSocket to send move');
      ws.sendMove(move);
    } else {
      console.log('→ Using HTTP mutation to send move');
      console.log('  Mutation data:', { gameId, move });
      makeMoveMutation.mutate({ gameId, move });
    }
  }, [gameId, gameState, makeMoveMutation, ws]);

  const handleNewGame = useCallback(() => {
    if (gameId) {
      gameApi.deleteGame(gameId).catch(console.error);
    }
    setGameId(null);
    setEvaluation(undefined);
    setHint(null);
  }, [gameId]);

  const handleResign = useCallback(async () => {
    if (!gameId) return;
    
    try {
      await gameApi.resignGame(gameId);
      // Refresh game state
      queryClient.invalidateQueries({ queryKey: ['game', gameId] });
    } catch (error) {
      console.error('Failed to resign:', error);
    }
  }, [gameId, queryClient]);

  const handleRequestHint = useCallback(() => {
    if (ws) {
      ws.requestHint();
    }
  }, [ws]);

  // Show hint on board if available
  useEffect(() => {
    if (hint && gameState) {
      // You could highlight the hint move on the board
      console.log('Hint:', hint);
    }
  }, [hint, gameState]);

  if (!gameId || !gameState) {
    return (
      <div className="min-h-screen bg-gray-100 dark:bg-gray-900 flex items-center justify-center p-4">
        <div className="max-w-md w-full">
          <h1 className="text-4xl font-bold text-center mb-8 text-gray-800 dark:text-white">
            Chess Engine
          </h1>
          <GameSettings onStartGame={handleStartGame} />
          {createGameMutation.isPending && (
            <p className="text-center mt-4">Creating game...</p>
          )}
          {createGameMutation.isError && (
            <p className="text-center mt-4 text-red-500">
              Error creating game: {createGameMutation.error?.message}
            </p>
          )}
          {gameId && !gameState && (
            <p className="text-center mt-4">
              Game created (ID: {gameId}), loading state...
            </p>
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-100 dark:bg-gray-900 p-4">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-4xl font-bold text-center mb-8 text-gray-800 dark:text-white">
          Chess Engine
        </h1>
        
        {hint && (
          <div className="mb-4 p-4 bg-blue-100 dark:bg-blue-900 rounded-lg text-center">
            <p className="text-blue-800 dark:text-blue-200">
              Hint: <span className="font-mono font-bold">{hint}</span>
            </p>
          </div>
        )}
        
        <div className="grid lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2">
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-4">
              {isLoading ? (
                <div className="aspect-square flex items-center justify-center">
                  <p className="text-gray-500 dark:text-gray-400">Loading...</p>
                </div>
              ) : (
                <ChessBoard
                  gameState={gameState}
                  playerColor={playerColor}
                  onMove={handleMove}
                  disabled={gameState.status !== 'in_progress'}
                />
              )}
            </div>
          </div>
          
          <div>
            <GameInfo
              gameState={gameState}
              evaluation={evaluation}
              onNewGame={handleNewGame}
              onResign={handleResign}
              onRequestHint={handleRequestHint}
            />
          </div>
        </div>
      </div>
    </div>
  );
}
