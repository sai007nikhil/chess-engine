'use client';

import { useState, useCallback, useEffect } from 'react';
import { Chessboard } from 'react-chessboard';
import { Chess, Square } from 'chess.js';
import { GameState, Color } from '@/types/chess';

interface ChessBoardProps {
  gameState: GameState;
  playerColor: Color;
  onMove: (from: string, to: string, promotion?: string) => void;
  disabled?: boolean;
}

export default function ChessBoard({ 
  gameState, 
  playerColor, 
  onMove, 
  disabled = false 
}: ChessBoardProps) {
  const [chess, setChess] = useState(() => new Chess());
  const [moveFrom, setMoveFrom] = useState<Square | null>(null);
  const [moveTo, setMoveTo] = useState<Square | null>(null);
  const [showPromotionDialog, setShowPromotionDialog] = useState(false);
  const [optionSquares, setOptionSquares] = useState<Record<string, any>>({});

  // Update chess instance when game state changes
  useEffect(() => {
    if (gameState.fen) {
      try {
        const newChess = new Chess();
        newChess.load(gameState.fen);
        setChess(newChess);
        console.log('Loaded FEN into chess.js:', gameState.fen);
        console.log('Chess.js turn:', newChess.turn());
      } catch (e) {
        console.error('Failed to load FEN:', e);
      }
    }
  }, [gameState.fen]);

  const getMoveOptions = useCallback((square: Square) => {
    const moves = chess.moves({ square, verbose: true });
    const newSquares: Record<string, any> = {};
    
    moves.forEach((move) => {
      newSquares[move.to] = {
        background:
          chess.get(move.to) && chess.get(move.to)?.color !== chess.get(square)?.color
            ? 'radial-gradient(circle, rgba(0,0,0,.1) 85%, transparent 85%)'
            : 'radial-gradient(circle, rgba(0,0,0,.1) 25%, transparent 25%)',
        borderRadius: '50%',
      };
    });
    
    newSquares[square] = {
      background: 'rgba(255, 255, 0, 0.4)',
    };
    
    return newSquares;
  }, [chess]);

  const onSquareClick = useCallback((square: Square) => {
    console.log('=== SQUARE CLICK DEBUG ===');
    console.log('Square:', square);
    console.log('Game turn:', gameState.turn, '(type:', typeof gameState.turn, ')');
    console.log('Player color:', playerColor, '(type:', typeof playerColor, ')');
    console.log('Chess.js turn:', chess.turn(), '(w=white, b=black)');
    console.log('Disabled:', disabled);
    console.log('Turn check:', gameState.turn === playerColor ? 'PASS' : 'FAIL');
    
    if (disabled || gameState.turn !== playerColor) {
      console.log('❌ Click blocked - disabled:', disabled, 'wrong turn:', gameState.turn !== playerColor);
      return;
    }

    // If clicking on a piece that can move, show its moves
    const piece = chess.get(square);
    const expectedColor = gameState.turn === 'white' ? 'w' : 'b';
    if (piece && piece.color === expectedColor) {
      setMoveFrom(square);
      setOptionSquares(getMoveOptions(square));
      return;
    }

    // If we have a piece selected and clicking on a valid move square
    if (moveFrom) {
      const moves = chess.moves({ square: moveFrom, verbose: true });
      const foundMove = moves.find((m) => m.to === square);
      
      if (foundMove) {
        // Check if it's a promotion
        const currentTurn = gameState.turn === 'white' ? 'w' : 'b';
        if (
          ((foundMove.piece === 'p' && square[1] === '8' && currentTurn === 'w') ||
           (foundMove.piece === 'p' && square[1] === '1' && currentTurn === 'b'))
        ) {
          setMoveTo(square);
          setShowPromotionDialog(true);
        } else {
          // Make the move
          onMove(moveFrom, square);
          setMoveFrom(null);
          setOptionSquares({});
        }
      } else {
        // Clicking on an invalid square, reset selection
        setMoveFrom(null);
        setOptionSquares({});
      }
    }
  }, [chess, disabled, gameState.turn, getMoveOptions, moveFrom, onMove, playerColor]);

  const onPromotionPieceSelect = useCallback((piece?: string) => {
    if (moveFrom && moveTo && piece) {
      onMove(moveFrom, moveTo, piece);
    }
    
    setMoveFrom(null);
    setMoveTo(null);
    setShowPromotionDialog(false);
    setOptionSquares({});
  }, [moveFrom, moveTo, onMove]);

  const onPieceDrop = useCallback((sourceSquare: Square, targetSquare: Square, piece: string) => {
    console.log('=== PIECE DROP DEBUG ===');
    console.log('From:', sourceSquare, 'To:', targetSquare, 'Piece:', piece);
    console.log('Game turn:', gameState.turn, '(type:', typeof gameState.turn, ')');
    console.log('Player color:', playerColor, '(type:', typeof playerColor, ')');
    console.log('Disabled:', disabled);
    console.log('Turn check:', gameState.turn === playerColor ? 'PASS' : 'FAIL');
    
    if (disabled) {
      console.log('❌ Drop blocked - game disabled');
      return false;
    }
    
    if (gameState.turn !== playerColor) {
      console.log('❌ Drop blocked - not player turn');
      console.log('  Expected turn:', playerColor);
      console.log('  Current turn:', gameState.turn);
      return false;
    }

    // Don't validate locally - just send to server
    // The server will validate and update the board
    const promotion = (piece[1] === 'P' && (targetSquare[1] === '8' || targetSquare[1] === '1')) 
                      ? 'q' : undefined;
    
    console.log('→ Sending move to server:', sourceSquare + targetSquare, 'promotion:', promotion);
    onMove(sourceSquare, targetSquare, promotion);
    
    // Return false to prevent the board from updating locally
    // The board will update when we get the response from the server
    return false;
  }, [disabled, gameState.turn, onMove, playerColor]);

  // Custom square styles for last move and check
  const customSquareStyles = useCallback(() => {
    const styles = { ...optionSquares };
    
    // Highlight last move
    if (gameState.last_move && gameState.last_move.length >= 4) {
      const from = gameState.last_move.substring(0, 2);
      const to = gameState.last_move.substring(2, 4);
      
      styles[from] = {
        ...styles[from],
        backgroundColor: 'rgba(255, 255, 0, 0.2)',
      };
      styles[to] = {
        ...styles[to],
        backgroundColor: 'rgba(255, 255, 0, 0.2)',
      };
    }
    
    // Highlight king in check
    if (gameState.in_check) {
      const kingSquare = findKingSquare();
      if (kingSquare) {
        styles[kingSquare] = {
          ...styles[kingSquare],
          backgroundColor: 'rgba(255, 0, 0, 0.5)',
        };
      }
    }
    
    return styles;
  }, [gameState.in_check, gameState.last_move, optionSquares]);

  const findKingSquare = useCallback((): Square | null => {
    const board = chess.board();
    const expectedColor = gameState.turn === 'white' ? 'w' : 'b';
    for (let i = 0; i < 8; i++) {
      for (let j = 0; j < 8; j++) {
        const piece = board[i][j];
        if (piece && piece.type === 'k' && piece.color === expectedColor) {
          const file = String.fromCharCode(97 + j);
          const rank = String(8 - i);
          return `${file}${rank}` as Square;
        }
      }
    }
    return null;
  }, [chess, gameState.turn]);

  return (
    <>
      <Chessboard
        position={gameState.fen}
        onSquareClick={onSquareClick}
        onPieceDrop={onPieceDrop}
        boardOrientation={playerColor}
        customSquareStyles={customSquareStyles()}
        customBoardStyle={{
          borderRadius: '4px',
          boxShadow: '0 2px 10px rgba(0, 0, 0, 0.5)',
        }}
        areArrowsAllowed={false}
        showPromotionDialog={showPromotionDialog}
        promotionDialogVariant="modal"
        onPromotionPieceSelect={onPromotionPieceSelect}
      />
    </>
  );
}