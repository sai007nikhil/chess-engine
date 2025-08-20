'use client';

import { GameState } from '@/types/chess';

interface GameInfoProps {
  gameState: GameState;
  evaluation?: number;
  onNewGame: () => void;
  onResign: () => void;
  onRequestHint: () => void;
}

export default function GameInfo({
  gameState,
  evaluation,
  onNewGame,
  onResign,
  onRequestHint,
}: GameInfoProps) {
  const getStatusMessage = () => {
    switch (gameState.status) {
      case 'checkmate':
        return `Checkmate! ${gameState.turn === 'white' ? 'Black' : 'White'} wins!`;
      case 'stalemate':
        return 'Stalemate! The game is a draw.';
      case 'draw':
        return 'Draw!';
      case 'resigned':
        return 'Game resigned.';
      default:
        if (gameState.in_check) {
          return `${gameState.turn === 'white' ? 'White' : 'Black'} is in check!`;
        }
        return `${gameState.turn === 'white' ? 'White' : 'Black'} to move`;
    }
  };

  const formatEvaluation = (eval_: number | undefined) => {
    if (eval_ === undefined) return '0.00';
    if (Math.abs(eval_) > 900) {
      return eval_ > 0 ? 'M' : '-M';
    }
    return eval_ > 0 ? `+${eval_.toFixed(2)}` : eval_.toFixed(2);
  };

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6">
      <h2 className="text-2xl font-bold mb-4 text-gray-800 dark:text-white">
        Game Information
      </h2>
      
      <div className="space-y-4">
        {/* Status */}
        <div>
          <h3 className="text-sm font-semibold text-gray-600 dark:text-gray-400">
            Status
          </h3>
          <p className={`text-lg font-medium ${
            gameState.in_check ? 'text-red-600' : 'text-gray-800 dark:text-white'
          }`}>
            {getStatusMessage()}
          </p>
        </div>

        {/* Evaluation */}
        {evaluation !== undefined && (
          <div>
            <h3 className="text-sm font-semibold text-gray-600 dark:text-gray-400">
              Evaluation
            </h3>
            <p className="text-lg font-medium text-gray-800 dark:text-white">
              {formatEvaluation(evaluation)}
            </p>
          </div>
        )}

        {/* Move List */}
        <div>
          <h3 className="text-sm font-semibold text-gray-600 dark:text-gray-400 mb-2">
            Moves ({gameState.moves.length})
          </h3>
          <div className="bg-gray-50 dark:bg-gray-700 rounded p-2 max-h-32 overflow-y-auto">
            {gameState.moves.length > 0 ? (
              <div className="text-sm font-mono text-gray-700 dark:text-gray-300">
                {gameState.moves.map((move, i) => (
                  <span key={i}>
                    {i % 2 === 0 && (
                      <span className="text-gray-500">
                        {Math.floor(i / 2) + 1}.
                      </span>
                    )}
                    {' '}{move}{' '}
                  </span>
                ))}
              </div>
            ) : (
              <p className="text-sm text-gray-500 dark:text-gray-400">
                No moves yet
              </p>
            )}
          </div>
        </div>

        {/* Actions */}
        <div className="flex gap-2 pt-4">
          <button
            onClick={onNewGame}
            className="flex-1 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors"
          >
            New Game
          </button>
          
          {gameState.status === 'in_progress' && (
            <>
              <button
                onClick={onRequestHint}
                className="flex-1 px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 transition-colors"
              >
                Hint
              </button>
              
              <button
                onClick={onResign}
                className="flex-1 px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 transition-colors"
              >
                Resign
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  );
}