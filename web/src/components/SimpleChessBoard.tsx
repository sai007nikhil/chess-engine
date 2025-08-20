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

const pieceUnicode: Record<string, string> = {
  'K': '♔', 'Q': '♕', 'R': '♖', 'B': '♗', 'N': '♘', 'P': '♙',
  'k': '♚', 'q': '♛', 'r': '♜', 'b': '♝', 'n': '♞', 'p': '♟',
};

export default function SimpleChessBoard({ 
  gameState, 
  playerColor, 
  onMove, 
  disabled = false 
}: ChessBoardProps) {
  const [chess, setChess] = useState<Chess>(new Chess());
  const [selectedSquare, setSelectedSquare] = useState<string | null>(null);
  const [board, setBoard] = useState<any[][]>([]);

  useEffect(() => {
    const newChess = new Chess();
    if (gameState.fen) {
      try {
        newChess.load(gameState.fen);
        setChess(newChess);
        setBoard(newChess.board());
      } catch (e) {
        console.error('Failed to load FEN:', e);
      }
    }
  }, [gameState.fen]);

  const squareColor = (row: number, col: number) => {
    return (row + col) % 2 === 0 ? 'bg-amber-200' : 'bg-amber-600';
  };

  const getSquareName = (row: number, col: number) => {
    const file = String.fromCharCode(97 + col); // a-h
    const rank = String(8 - row); // 8-1
    return playerColor === 'white' ? `${file}${rank}` : `${String.fromCharCode(104 - col)}${String(row + 1)}`;
  };

  const handleSquareClick = (row: number, col: number) => {
    console.log('=== SQUARE CLICK ===');
    console.log('Row:', row, 'Col:', col);
    console.log('Disabled:', disabled);
    console.log('Game turn:', gameState.turn);
    console.log('Player color:', playerColor);
    
    if (disabled || gameState.turn !== playerColor) {
      console.log('Not your turn or game disabled');
      return;
    }

    const square = getSquareName(row, col);
    console.log('Square name:', square);
    console.log('Currently selected:', selectedSquare);

    if (selectedSquare) {
      // Try to make a move
      console.log('Attempting move:', selectedSquare, '->', square);
      
      // Update the board immediately
      try {
        const move = chess.move({ from: selectedSquare, to: square });
        if (move) {
          // Move was valid - update the board immediately
          setBoard(chess.board());
          // Send move to server
          onMove(selectedSquare, square);
        }
      } catch (e) {
        console.log('Invalid move');
      }
      
      setSelectedSquare(null);
    } else {
      // Select a piece
      const piece = chess.get(square as any);
      console.log('Piece at square:', piece);
      
      if (piece && ((piece.color === 'w' && gameState.turn === 'white') || 
                   (piece.color === 'b' && gameState.turn === 'black'))) {
        console.log('Selected piece at:', square);
        setSelectedSquare(square);
      } else {
        console.log('No valid piece to select');
      }
    }
  };

  const renderBoard = () => {
    const displayBoard = playerColor === 'white' ? board : board.slice().reverse().map(row => row.slice().reverse());
    
    return displayBoard.map((row, rowIndex) => (
      <div key={rowIndex} className="flex">
        {row.map((piece, colIndex) => {
          const actualRow = playerColor === 'white' ? rowIndex : 7 - rowIndex;
          const actualCol = playerColor === 'white' ? colIndex : 7 - colIndex;
          const square = getSquareName(actualRow, actualCol);
          const isSelected = square === selectedSquare;
          
          return (
            <div
              key={`${rowIndex}-${colIndex}`}
              className={`
                w-16 h-16 flex items-center justify-center cursor-pointer text-5xl
                ${squareColor(rowIndex, colIndex)}
                ${isSelected ? 'ring-4 ring-yellow-400' : ''}
                hover:opacity-80
              `}
              onClick={() => handleSquareClick(actualRow, actualCol)}
            >
              {piece && pieceUnicode[piece.color === 'w' ? piece.type.toUpperCase() : piece.type.toLowerCase()]}
            </div>
          );
        })}
      </div>
    ));
  };

  return (
    <div>
      <div className="mb-2 text-sm">
        {selectedSquare ? `Selected: ${selectedSquare}` : 'Click a piece to select'}
      </div>
      <div className="inline-block border-2 border-gray-800">
        {renderBoard()}
      </div>
    </div>
  );
}