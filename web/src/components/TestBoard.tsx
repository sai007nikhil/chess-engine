'use client';

import { useState } from 'react';
import { Chessboard } from 'react-chessboard';
import { Chess } from 'chess.js';

export default function TestBoard() {
  const [game, setGame] = useState(new Chess());

  function onDrop(sourceSquare: string, targetSquare: string) {
    console.log('Test onDrop:', sourceSquare, '->', targetSquare);
    
    const gameCopy = new Chess(game.fen());
    const move = gameCopy.move({
      from: sourceSquare,
      to: targetSquare,
      promotion: 'q', // always promote to queen for simplicity
    });

    // Illegal move
    if (move === null) {
      console.log('Illegal move');
      return false;
    }

    console.log('Legal move, updating board');
    setGame(gameCopy);
    return true;
  }

  return (
    <div>
      <h2>Simple Test Board</h2>
      <p>FEN: {game.fen()}</p>
      <p>Turn: {game.turn() === 'w' ? 'White' : 'Black'}</p>
      <div style={{ width: '400px' }}>
        <Chessboard
          position={game.fen()}
          onPieceDrop={onDrop}
        />
      </div>
    </div>
  );
}