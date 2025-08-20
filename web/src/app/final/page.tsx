'use client';

import { useState, useEffect } from 'react';
import { Chess } from 'chess.js';

export default function FinalTest() {
  const [ChessboardComponent, setChessboardComponent] = useState<any>(null);
  const [game, setGame] = useState<Chess | null>(null);
  const [draggedFrom, setDraggedFrom] = useState<string | null>(null);

  useEffect(() => {
    // Initialize chess game
    setGame(new Chess());
    
    // Load Chessboard dynamically
    import('react-chessboard').then((module) => {
      console.log('Chessboard module loaded:', module);
      setChessboardComponent(() => module.Chessboard);
    }).catch(err => {
      console.error('Failed to load Chessboard:', err);
    });
  }, []);

  if (!ChessboardComponent || !game) {
    return <div className="p-8">Loading...</div>;
  }

  // Try multiple event handlers to see which ones fire
  const handlePieceDrop = (sourceSquare: string, targetSquare: string, piece: string) => {
    console.log('=== onPieceDrop fired ===');
    console.log('Source:', sourceSquare);
    console.log('Target:', targetSquare);
    console.log('Piece:', piece);
    
    try {
      const move = game.move({
        from: sourceSquare,
        to: targetSquare,
        promotion: 'q'
      });
      
      if (move) {
        const newGame = new Chess(game.fen());
        setGame(newGame);
        console.log('Move successful:', move.san);
        return true;
      }
    } catch (e) {
      console.error('Move error:', e);
    }
    
    console.log('Invalid move');
    return false;
  };

  const handleDragBegin = (piece: string, sourceSquare: string) => {
    console.log('=== onPieceDragBegin fired ===');
    console.log('Piece:', piece);
    console.log('From:', sourceSquare);
    setDraggedFrom(sourceSquare);
  };

  const handleDragEnd = (piece: string, sourceSquare: string) => {
    console.log('=== onPieceDragEnd fired ===');
    console.log('Piece:', piece);
    console.log('From:', sourceSquare);
    setDraggedFrom(null);
  };

  const handleSquareClick = (square: string) => {
    console.log('=== onSquareClick fired ===');
    console.log('Square:', square);
    
    // Try click-to-move as alternative
    if (draggedFrom && draggedFrom !== square) {
      console.log('Attempting click move:', draggedFrom, '->', square);
      handlePieceDrop(draggedFrom, square, '');
      setDraggedFrom(null);
    } else if (game.get(square as any)) {
      setDraggedFrom(square);
      console.log('Selected piece at:', square);
    }
  };

  const handlePieceClick = (piece: string, square: string) => {
    console.log('=== onPieceClick fired ===');
    console.log('Piece:', piece);
    console.log('Square:', square);
  };

  const handleSquareRightClick = (square: string) => {
    console.log('=== onSquareRightClick fired ===');
    console.log('Square:', square);
  };

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold mb-4">Final Comprehensive Test</h1>
      <div className="mb-4 p-4 bg-gray-100 rounded">
        <p className="font-bold">Instructions:</p>
        <ol className="list-decimal list-inside">
          <li>Open browser console (F12)</li>
          <li>Try dragging a piece - check if drag events fire</li>
          <li>Try clicking a piece then clicking destination - check if click events fire</li>
          <li>Try right-clicking - check if right-click events fire</li>
        </ol>
      </div>
      
      <div className="mb-4">
        <p>Turn: {game.turn() === 'w' ? 'White' : 'Black'}</p>
        <p>Selected: {draggedFrom || 'None'}</p>
        <p>FEN: <code className="text-xs">{game.fen()}</code></p>
      </div>

      <div style={{ width: '500px' }}>
        <ChessboardComponent
          position={game.fen()}
          onPieceDrop={handlePieceDrop}
          onPieceDragBegin={handleDragBegin}
          onPieceDragEnd={handleDragEnd}
          onSquareClick={handleSquareClick}
          onPieceClick={handlePieceClick}
          onSquareRightClick={handleSquareRightClick}
          boardOrientation="white"
          arePiecesDraggable={true}
          animationDuration={200}
          customBoardStyle={{
            borderRadius: '4px',
            boxShadow: '0 5px 15px rgba(0, 0, 0, 0.5)'
          }}
        />
      </div>

      <button 
        onClick={() => {
          setGame(new Chess());
          setDraggedFrom(null);
        }}
        className="mt-4 px-4 py-2 bg-blue-500 text-white rounded"
      >
        Reset Board
      </button>

      <div className="mt-4 p-4 bg-yellow-100 rounded">
        <p className="font-bold">Alternative: Click-to-Move</p>
        <p>If drag doesn't work, try clicking a piece then clicking the destination square.</p>
      </div>
    </div>
  );
}