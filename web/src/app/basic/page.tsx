'use client';

import { useState, useEffect } from 'react';

export default function BasicTest() {
  const [ChessboardComponent, setChessboardComponent] = useState<any>(null);
  const [position, setPosition] = useState('start');
  const [moveCount, setMoveCount] = useState(0);

  useEffect(() => {
    // Dynamically import to avoid SSR issues
    import('react-chessboard').then((module) => {
      setChessboardComponent(() => module.Chessboard);
    });
  }, []);

  if (!ChessboardComponent) {
    return <div>Loading...</div>;
  }

  const onDrop = (sourceSquare: string, targetSquare: string) => {
    console.log(`Move ${moveCount + 1}: ${sourceSquare} -> ${targetSquare}`);
    setMoveCount(moveCount + 1);
    
    // Just move e2-e4 for any drag to test if drag/drop works at all
    setPosition('rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1');
    return true;
  };

  const reset = () => {
    setPosition('start');
    setMoveCount(0);
  };

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold mb-4">Basic Drag Test</h1>
      <p>Drag any piece. If working, board will show e2-e4 move.</p>
      <p>Moves attempted: {moveCount}</p>
      <button 
        onClick={reset}
        className="mb-4 px-4 py-2 bg-blue-500 text-white rounded"
      >
        Reset Board
      </button>
      <div style={{ width: '400px' }}>
        <ChessboardComponent 
          position={position}
          onPieceDrop={onDrop}
        />
      </div>
    </div>
  );
}