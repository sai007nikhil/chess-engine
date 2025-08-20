'use client';

import { useState, useEffect } from 'react';
import { Chessboard } from 'react-chessboard';
import { Chess } from 'chess.js';

export default function DebugPage() {
  const [game, setGame] = useState<Chess | null>(null);
  const [dragEnabled, setDragEnabled] = useState(true);

  useEffect(() => {
    const chess = new Chess();
    setGame(chess);
    console.log('Chess instance created:', chess);
    console.log('Initial FEN:', chess.fen());
    console.log('Initial turn:', chess.turn());
  }, []);

  if (!game) return <div>Loading...</div>;

  function onDrop(sourceSquare: string, targetSquare: string) {
    console.log('=== DEBUG onDrop ===');
    console.log('Source:', sourceSquare);
    console.log('Target:', targetSquare);
    console.log('Current FEN before move:', game.fen());
    console.log('Current turn:', game.turn());
    console.log('Drag enabled?', dragEnabled);
    
    try {
      const gameCopy = new Chess(game.fen());
      const move = gameCopy.move({
        from: sourceSquare,
        to: targetSquare,
        promotion: 'q',
      });
      
      console.log('Move result:', move);
      
      if (move) {
        console.log('✓ Valid move, updating board');
        console.log('New FEN:', gameCopy.fen());
        setGame(gameCopy);
        return true;
      } else {
        console.log('✗ Invalid move');
        return false;
      }
    } catch (error) {
      console.log('✗ Error making move:', error);
      return false;
    }
  }

  function onSquareClick(square: string) {
    console.log('Square clicked:', square);
  }

  function onSquareRightClick(square: string) {
    console.log('Square right-clicked:', square);
  }

  function onPieceClick(piece: string, square: string) {
    console.log('Piece clicked:', piece, 'at', square);
  }

  function onPieceDragBegin(piece: string, sourceSquare: string) {
    console.log('=== DRAG BEGIN ===');
    console.log('Piece:', piece);
    console.log('From:', sourceSquare);
  }

  function onPieceDragEnd(piece: string, sourceSquare: string) {
    console.log('=== DRAG END ===');
    console.log('Piece:', piece);
    console.log('From:', sourceSquare);
  }

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold mb-4">Debug Chess Board</h1>
      <div className="mb-4">
        <p>FEN: <code>{game.fen()}</code></p>
        <p>Turn: {game.turn() === 'w' ? 'White' : 'Black'}</p>
        <p>Drag enabled: {dragEnabled ? 'Yes' : 'No'}</p>
        <button 
          onClick={() => setDragEnabled(!dragEnabled)}
          className="px-4 py-2 bg-blue-500 text-white rounded mt-2"
        >
          Toggle Drag
        </button>
        <button 
          onClick={() => setGame(new Chess())}
          className="px-4 py-2 bg-green-500 text-white rounded mt-2 ml-2"
        >
          Reset Board
        </button>
      </div>
      <div style={{ width: '500px' }}>
        <Chessboard
          position={game.fen()}
          onPieceDrop={onDrop}
          onSquareClick={onSquareClick}
          onSquareRightClick={onSquareRightClick}
          onPieceClick={onPieceClick}
          onPieceDragBegin={onPieceDragBegin}
          onPieceDragEnd={onPieceDragEnd}
          arePiecesDraggable={dragEnabled}
          boardOrientation="white"
        />
      </div>
      <div className="mt-4">
        <h2 className="font-bold">Instructions:</h2>
        <ol className="list-decimal list-inside">
          <li>Open browser console (F12)</li>
          <li>Try to drag a piece</li>
          <li>Check console for "DRAG BEGIN" and "DRAG END" messages</li>
          <li>If you see those but not "onDrop", drag events work but drop is blocked</li>
          <li>If you see nothing, drag events are not firing at all</li>
        </ol>
      </div>
    </div>
  );
}