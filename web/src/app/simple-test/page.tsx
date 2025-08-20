'use client';

import dynamic from 'next/dynamic';
import { useState } from 'react';

// Dynamically import with no SSR
const Chessboard = dynamic(
  () => import('react-chessboard').then((mod) => mod.Chessboard),
  { 
    ssr: false,
    loading: () => <div>Loading board...</div>
  }
);

export default function SimpleTest() {
  const [fen, setFen] = useState('rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1');

  function onDrop(sourceSquare: string, targetSquare: string) {
    console.log('Simple test - piece dropped:', sourceSquare, '->', targetSquare);
    
    // Just update to show the move worked
    // This is not a valid chess move, just testing drag/drop
    setFen('rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1');
    return true;
  }

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold mb-4">Simple Drag Test (No SSR)</h1>
      <p className="mb-4">This uses dynamic import to avoid SSR issues.</p>
      <p className="mb-4">Try dragging any white piece. It should move e2-e4 regardless of what you drag.</p>
      <div style={{ width: '400px' }}>
        <Chessboard
          position={fen}
          onPieceDrop={onDrop}
        />
      </div>
    </div>
  );
}