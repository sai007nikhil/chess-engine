'use client';

import { useEffect, useState } from 'react';
import { Chess } from 'chess.js';

export default function WorkingPage() {
  const [ChessboardComponent, setChessboardComponent] = useState<any>(null);
  const [game, setGame] = useState(new Chess());

  useEffect(() => {
    // Dynamically import the Chessboard component
    import('react-chessboard').then((module) => {
      setChessboardComponent(() => module.Chessboard);
    });
  }, []);

  function makeAMove(move: {
    from: string;
    to: string;
    promotion?: string;
  }) {
    const gameCopy = new Chess(game.fen());
    const result = gameCopy.move(move);
    setGame(gameCopy);
    return result; // null if the move was illegal, the move object if the move was legal
  }

  function onDrop(sourceSquare: string, targetSquare: string) {
    console.log('Piece dropped:', sourceSquare, '->', targetSquare);
    
    const move = makeAMove({
      from: sourceSquare,
      to: targetSquare,
      promotion: 'q' // always promote to a queen for example simplicity
    });

    // illegal move
    if (move === null) {
      console.log('Illegal move');
      return false;
    }
    
    console.log('Legal move:', move.san);
    return true;
  }

  if (!ChessboardComponent) {
    return <div className="p-8">Loading chess board...</div>;
  }

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold mb-4">Working Chess Board</h1>
      <p className="mb-2">FEN: {game.fen()}</p>
      <p className="mb-4">Turn: {game.turn() === 'w' ? 'White' : 'Black'}</p>
      <div style={{ width: '500px' }}>
        <ChessboardComponent
          position={game.fen()}
          onPieceDrop={onDrop}
        />
      </div>
      <button 
        onClick={() => setGame(new Chess())}
        className="mt-4 px-4 py-2 bg-blue-500 text-white rounded"
      >
        Reset
      </button>
    </div>
  );
}