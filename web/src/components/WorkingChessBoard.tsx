'use client';

import { useState, useEffect } from 'react';
import { Chess } from 'chess.js';
import { GameState, Color } from '@/types/chess';

interface ChessBoardProps {
  gameState: GameState;
  playerColor: Color;
  onMove: (from: string, to: string, promotion?: string) => void;
  disabled?: boolean;
}

export default function WorkingChessBoard({ 
  gameState, 
  playerColor, 
  onMove, 
  disabled = false 
}: ChessBoardProps) {
  const [Chessboard, setChessboard] = useState<any>(null);
  const [chess, setChess] = useState<Chess | null>(null);

  // Load react-chessboard dynamically
  useEffect(() => {
    import('react-chessboard').then((mod) => {
      setChessboard(() => mod.Chessboard);
    });
    setChess(new Chess());
  }, []);

  // Update position when gameState changes
  useEffect(() => {
    if (chess && gameState.fen) {
      try {
        chess.load(gameState.fen);
        console.log('Updated position:', gameState.fen);
      } catch (e) {
        console.error('Failed to load FEN:', e);
      }
    }
  }, [gameState.fen, chess]);

  if (!Chessboard || !chess) {
    return (
      <div className="aspect-square flex items-center justify-center bg-gray-100 dark:bg-gray-800 rounded">
        <p className="text-gray-500 dark:text-gray-400">Loading chess board...</p>
      </div>
    );
  }

  function handleDrop(sourceSquare: string, targetSquare: string) {
    console.log('=== WORKING BOARD DROP ===');
    console.log('From:', sourceSquare, 'To:', targetSquare);
    console.log('Player color:', playerColor);
    console.log('Game turn:', gameState.turn);
    console.log('Disabled:', disabled);
    
    // Check if it's the player's turn
    if (disabled || gameState.turn !== playerColor) {
      console.log('Not player turn or disabled');
      return false;
    }

    // Send move to server without local validation
    console.log('Sending move to server...');
    onMove(sourceSquare, targetSquare);
    
    // Return false to prevent local update
    // The board will update when server responds
    return false;
  }

  return (
    <Chessboard
      position={gameState.fen}
      onPieceDrop={handleDrop}
      boardOrientation={playerColor}
      arePiecesDraggable={!disabled && gameState.turn === playerColor}
      customBoardStyle={{
        borderRadius: '4px',
        boxShadow: '0 2px 10px rgba(0, 0, 0, 0.5)',
      }}
    />
  );
}