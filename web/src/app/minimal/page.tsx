'use client';

import { useState } from 'react';
import { Chessboard } from 'react-chessboard';

export default function MinimalTest() {
  const [fen, setFen] = useState('rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1');

  function onDrop(sourceSquare: string, targetSquare: string) {
    console.log('=== MINIMAL TEST DROP ===');
    console.log('From:', sourceSquare);
    console.log('To:', targetSquare);
    console.log('Returning false to prevent move');
    
    // For now, just log and prevent the move
    // This tests if drag-and-drop events are firing at all
    return false;
  }

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold mb-4">Minimal Drag Test</h1>
      <p className="mb-4">Try to drag any piece. Check console for output.</p>
      <p className="mb-4">Current FEN: {fen}</p>
      <div style={{ width: '500px' }}>
        <Chessboard
          position={fen}
          onPieceDrop={onDrop}
        />
      </div>
    </div>
  );
}