'use client';

import { useState, useEffect, useCallback } from 'react';
import { Chess, Square } from 'chess.js';
import { GameState, Color } from '@/types/chess';

interface ChessBoardProps {
  gameState: GameState;
  playerColor: Color;
  onMove: (from: string, to: string, promotion?: string) => void;
  disabled?: boolean;
}

export default function ClickableChessBoard({ 
  gameState, 
  playerColor, 
  onMove, 
  disabled = false 
}: ChessBoardProps) {
  const [ChessboardComponent, setChessboardComponent] = useState<any>(null);
  const [chess, setChess] = useState<Chess | null>(null);
  const [selectedSquare, setSelectedSquare] = useState<string | null>(null);
  const [possibleMoves, setPossibleMoves] = useState<string[]>([]);

  useEffect(() => {
    console.log('Loading Chessboard component...');
    import('react-chessboard').then((module) => {
      console.log('Chessboard loaded successfully');
      setChessboardComponent(() => module.Chessboard);
    }).catch(err => {
      console.error('Failed to load Chessboard:', err);
    });
    
    const newChess = new Chess();
    if (gameState.fen) {
      try {
        newChess.load(gameState.fen);
        console.log('FEN loaded:', gameState.fen);
      } catch (e) {
        console.error('Failed to load FEN:', e);
      }
    }
    setChess(newChess);
  }, [gameState.fen]);

  const getMoveOptions = useCallback((square: string) => {
    if (!chess) return {};
    
    const moves = chess.moves({ square: square as Square, verbose: true });
    const options: Record<string, any> = {};
    
    moves.forEach((move) => {
      options[move.to] = {
        background: chess.get(move.to as Square) 
          ? 'radial-gradient(circle, rgba(255,0,0,0.3) 85%, transparent 85%)'
          : 'radial-gradient(circle, rgba(0,255,0,0.3) 25%, transparent 25%)',
        borderRadius: '50%',
      };
    });
    
    // Highlight selected square
    options[square] = {
      background: 'rgba(255, 255, 0, 0.4)',
    };
    
    return options;
  }, [chess]);

  const handleSquareClick = useCallback((square: string) => {
    console.log('=== SQUARE CLICKED ===');
    console.log('Square:', square);
    console.log('Chess exists:', !!chess);
    console.log('Disabled:', disabled);
    console.log('Game turn:', gameState.turn);
    console.log('Player color:', playerColor);
    console.log('Turn matches:', gameState.turn === playerColor);
    
    if (!chess || disabled || gameState.turn !== playerColor) {
      console.log('Click blocked!');
      return;
    }

    // If we have a selected square
    if (selectedSquare) {
      // Check if this is a valid move
      const moves = chess.moves({ square: selectedSquare as Square, verbose: true });
      const move = moves.find(m => m.to === square);
      
      if (move) {
        // Make the move
        const promotion = move.promotion ? 'q' : undefined;
        onMove(selectedSquare, square, promotion);
        setSelectedSquare(null);
        setPossibleMoves([]);
      } else if (chess.get(square as Square)) {
        // Select new piece
        const piece = chess.get(square as Square);
        if (piece && ((piece.color === 'w' && gameState.turn === 'white') || 
                     (piece.color === 'b' && gameState.turn === 'black'))) {
          setSelectedSquare(square);
          const moves = chess.moves({ square: square as Square, verbose: true });
          setPossibleMoves(moves.map(m => m.to));
        } else {
          setSelectedSquare(null);
          setPossibleMoves([]);
        }
      } else {
        // Clicked on empty square that's not a valid move
        setSelectedSquare(null);
        setPossibleMoves([]);
      }
    } else {
      // No square selected, select this one if it has a piece
      const piece = chess.get(square as Square);
      if (piece && ((piece.color === 'w' && gameState.turn === 'white') || 
                   (piece.color === 'b' && gameState.turn === 'black'))) {
        setSelectedSquare(square);
        const moves = chess.moves({ square: square as Square, verbose: true });
        setPossibleMoves(moves.map(m => m.to));
      }
    }
  }, [chess, selectedSquare, disabled, gameState.turn, playerColor, onMove]);

  // Try drag and drop, but fall back to click if it doesn't work
  const handlePieceDrop = useCallback((sourceSquare: string, targetSquare: string) => {
    if (disabled || gameState.turn !== playerColor) {
      return false;
    }
    
    onMove(sourceSquare, targetSquare);
    return false;
  }, [disabled, gameState.turn, playerColor, onMove]);

  if (!ChessboardComponent || !chess) {
    return (
      <div className="aspect-square flex items-center justify-center bg-gray-100 dark:bg-gray-800 rounded">
        <p className="text-gray-500 dark:text-gray-400">Loading chess board...</p>
      </div>
    );
  }

  const customSquareStyles: Record<string, any> = {};
  
  // Highlight selected square and possible moves
  if (selectedSquare) {
    customSquareStyles[selectedSquare] = {
      background: 'rgba(255, 255, 0, 0.4)',
    };
    
    possibleMoves.forEach(move => {
      customSquareStyles[move] = {
        background: chess.get(move as Square)
          ? 'radial-gradient(circle, rgba(255,0,0,0.3) 85%, transparent 85%)'
          : 'radial-gradient(circle, rgba(0,255,0,0.3) 25%, transparent 25%)',
        borderRadius: '50%',
      };
    });
  }
  
  // Highlight last move
  if (gameState.last_move && gameState.last_move.length >= 4) {
    const from = gameState.last_move.substring(0, 2);
    const to = gameState.last_move.substring(2, 4);
    customSquareStyles[from] = {
      ...customSquareStyles[from],
      backgroundColor: 'rgba(255, 255, 0, 0.2)',
    };
    customSquareStyles[to] = {
      ...customSquareStyles[to],
      backgroundColor: 'rgba(255, 255, 0, 0.2)',
    };
  }

  console.log('Rendering ChessboardComponent with props:', {
    position: gameState.fen,
    boardOrientation: playerColor,
    arePiecesDraggable: !disabled && gameState.turn === playerColor
  });

  return (
    <>
      <div className="mb-2 text-sm text-gray-600 dark:text-gray-400">
        {selectedSquare ? `Selected: ${selectedSquare}. Click destination to move.` : 'Click a piece to select it'}
      </div>
      <div 
        onClick={(e) => {
          console.log('Board container clicked');
          const target = e.target as HTMLElement;
          console.log('Clicked element:', target.tagName, target.className);
        }}
      >
        <ChessboardComponent
          position={gameState.fen}
          onSquareClick={handleSquareClick}
          onPieceDrop={handlePieceDrop}
          boardOrientation={playerColor}
          customSquareStyles={customSquareStyles}
          customBoardStyle={{
            borderRadius: '4px',
            boxShadow: '0 2px 10px rgba(0, 0, 0, 0.5)',
          }}
          arePiecesDraggable={!disabled && gameState.turn === playerColor}
        />
      </div>
    </>
  );
}