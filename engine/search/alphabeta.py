"""Alpha-beta search with iterative deepening."""

import time
from dataclasses import dataclass
from typing import Optional

from engine.constants import Color
from engine.eval import evaluate
from engine.make_unmake import make_move, unmake_move
from engine.move import Move
from engine.movegen import generate_legal_moves, is_in_check
from engine.search.ordering import MoveOrderer
from engine.search.quiescence import quiescence_search
from engine.search.time_manager import TimeControl, TimeManager
from engine.search.tt import NodeType, TranspositionTable
from engine.state import GameState


@dataclass
class SearchResult:
    """Result of a search."""
    
    best_move: Optional[Move]
    score: int
    depth: int
    nodes: int
    time_ms: int
    pv: list[Move]  # Principal variation
    nps: int = 0


class Searcher:
    """Main search class."""
    
    def __init__(self, tt_size_mb: int = 64) -> None:
        """Initialize searcher."""
        self.tt = TranspositionTable(tt_size_mb)
        self.orderer = MoveOrderer()
        self.time_manager = TimeManager()
        self.nodes = 0
        self.max_depth = 0
        self.pv_length: list[int] = []
        self.pv_table: list[list[Move]] = []
        self.stop_search = False
        
    def search(
        self,
        state: GameState,
        depth: int,
        time_control: Optional[TimeControl] = None,
    ) -> SearchResult:
        """
        Search for the best move.
        
        Args:
            state: Current position
            depth: Maximum depth to search
            time_control: Time control settings
            
        Returns:
            Search result with best move and statistics
        """
        if time_control:
            return self.iterative_deepening(state, time_control)
        else:
            # Fixed depth search
            tc = TimeControl(depth=depth)
            return self.iterative_deepening(state, tc)
            
    def iterative_deepening(
        self,
        state: GameState,
        time_control: TimeControl,
    ) -> SearchResult:
        """
        Iterative deepening search.
        
        Args:
            state: Current position
            time_control: Time control settings
            
        Returns:
            Search result
        """
        self.tt.new_search()
        self.orderer.clear()
        self.time_manager.start_search(time_control, state.side_to_move == Color.WHITE)
        self.nodes = 0
        self.stop_search = False
        
        best_move = None
        best_score = 0
        max_depth = time_control.depth if time_control.depth else 64
        
        # Iterative deepening loop
        for depth in range(1, max_depth + 1):
            self.max_depth = depth
            self.pv_length = [0] * 64
            self.pv_table = [[Move(0, 0, 0)] * 64 for _ in range(64)]
            
            # Search with aspiration window
            alpha = -50000
            beta = 50000
            
            score = self._alphabeta(
                state,
                depth,
                alpha,
                beta,
                0,  # ply
                True,  # is_pv
            )
            
            # Check if search was stopped
            if self.stop_search:
                break
                
            # Update best move
            if self.pv_length[0] > 0:
                best_move = self.pv_table[0][0]
                best_score = score
                
            # Check time
            if self.time_manager.should_stop(depth, True):
                break
                
            # Print info (for UCI) - only if verbose
            if hasattr(self, '_uci_output') and self._uci_output:
                elapsed = self.time_manager.elapsed_ms()
                nps = self.time_manager.get_nps()
                pv = self._get_pv()
                print(f"info depth {depth} score cp {score} nodes {self.nodes} time {elapsed} nps {nps} pv {' '.join(m.to_uci() for m in pv)}")
            
            # Stop if we found checkmate
            if abs(score) > 29000:
                break
                
        # Return result
        elapsed = self.time_manager.elapsed_ms()
        return SearchResult(
            best_move=best_move,
            score=best_score,
            depth=depth,
            nodes=self.nodes,
            time_ms=elapsed,
            pv=self._get_pv(),
            nps=self.time_manager.get_nps(),
        )
        
    def _alphabeta(
        self,
        state: GameState,
        depth: int,
        alpha: int,
        beta: int,
        ply: int,
        is_pv: bool,
    ) -> int:
        """
        Alpha-beta search with transposition table.
        
        Args:
            state: Current position
            depth: Remaining depth
            alpha: Alpha bound
            beta: Beta bound
            ply: Current ply from root
            is_pv: Is this a PV node
            
        Returns:
            Evaluation score
        """
        # Check time periodically
        if self.time_manager.should_check_time():
            if self.time_manager.should_stop(self.max_depth):
                self.stop_search = True
                return 0
                
        self.nodes += 1
        
        # Clear PV for this ply
        self.pv_length[ply] = ply
        
        # Check for draw by repetition or 50-move rule
        if state.halfmove_clock >= 100:
            return 0
            
        # Mate distance pruning
        mate_value = 30000 - ply
        if alpha >= mate_value:
            return alpha
        if beta <= -mate_value:
            return beta
            
        # Transposition table probe
        tt_entry = self.tt.probe(state.hash_value)
        tt_move = None
        
        if tt_entry:
            tt_move = tt_entry.best_move
            
            # Can we use the stored value?
            if tt_entry.depth >= depth:
                if tt_entry.node_type == NodeType.EXACT:
                    return tt_entry.score
                elif tt_entry.node_type == NodeType.LOWER and tt_entry.score >= beta:
                    return beta
                elif tt_entry.node_type == NodeType.UPPER and tt_entry.score <= alpha:
                    return alpha
                    
        # Quiescence search at leaf nodes
        if depth <= 0:
            return quiescence_search(state, alpha, beta)
            
        # Null move pruning (not in PV nodes or when in check)
        in_check = is_in_check(state, state.side_to_move)
        
        if not is_pv and not in_check and depth >= 3:
            # Make null move (just switch sides)
            state.side_to_move = Color.BLACK if state.side_to_move == Color.WHITE else Color.WHITE
            
            # Search with reduced depth
            null_score = -self._alphabeta(
                state,
                depth - 3,
                -beta,
                -beta + 1,
                ply + 1,
                False,
            )
            
            # Unmake null move
            state.side_to_move = Color.BLACK if state.side_to_move == Color.WHITE else Color.WHITE
            
            # Cutoff if null move is too good
            if null_score >= beta:
                return beta
                
        # Generate and order moves
        moves = generate_legal_moves(state)
        
        # Check for checkmate or stalemate
        if not moves:
            if in_check:
                return -30000 + ply  # Checkmate
            else:
                return 0  # Stalemate
                
        # Order moves
        moves = self.orderer.order_moves(moves, ply, tt_move)
        
        # Search moves
        best_score = -50000
        best_move = None
        node_type = NodeType.UPPER
        moves_searched = 0
        
        for move in moves:
            # Make move
            undo = make_move(state, move)
            
            # Late move reduction (LMR)
            reduction = 0
            if (not is_pv and 
                not in_check and 
                depth >= 3 and 
                moves_searched >= 4 and
                not move.is_capture() and
                not move.is_promotion()):
                reduction = 1
                
            # Principal variation search (PVS)
            if moves_searched == 0:
                # First move - full window search
                score = -self._alphabeta(
                    state,
                    depth - 1 - reduction,
                    -beta,
                    -alpha,
                    ply + 1,
                    is_pv,
                )
            else:
                # Other moves - null window search
                score = -self._alphabeta(
                    state,
                    depth - 1 - reduction,
                    -alpha - 1,
                    -alpha,
                    ply + 1,
                    False,
                )
                
                # Re-search if failed high
                if score > alpha and score < beta:
                    score = -self._alphabeta(
                        state,
                        depth - 1,
                        -beta,
                        -alpha,
                        ply + 1,
                        is_pv,
                    )
                    
            # Unmake move
            unmake_move(state, undo)
            
            moves_searched += 1
            
            # Update best score
            if score > best_score:
                best_score = score
                best_move = move
                
                # Update PV
                self.pv_table[ply][ply] = move
                for i in range(ply + 1, self.pv_length[ply + 1]):
                    self.pv_table[ply][i] = self.pv_table[ply + 1][i]
                self.pv_length[ply] = self.pv_length[ply + 1]
                
            # Beta cutoff
            if score >= beta:
                # Update killers and history
                self.orderer.update_killer(move.encode(), ply)
                self.orderer.update_history(move, depth, True)
                
                # Store in TT
                self.tt.store(
                    state.hash_value,
                    depth,
                    beta,
                    NodeType.LOWER,
                    move.encode(),
                )
                
                return beta
                
            # Update alpha
            if score > alpha:
                alpha = score
                node_type = NodeType.EXACT
                
        # Store in transposition table
        if best_move:
            self.tt.store(
                state.hash_value,
                depth,
                best_score,
                node_type,
                best_move.encode() if best_move else None,
            )
            
        return best_score
        
    def _get_pv(self) -> list[Move]:
        """Get the principal variation."""
        pv = []
        for i in range(self.pv_length[0]):
            pv.append(self.pv_table[0][i])
        return pv


def search(
    state: GameState,
    depth: int = 6,
    time_ms: Optional[int] = None,
) -> SearchResult:
    """
    Convenience function to search a position.
    
    Args:
        state: Position to search
        depth: Maximum depth
        time_ms: Time limit in milliseconds
        
    Returns:
        Search result
    """
    searcher = Searcher()
    
    if time_ms:
        tc = TimeControl(movetime=time_ms)
    else:
        tc = TimeControl(depth=depth)
        
    return searcher.search(state, depth, tc)


def iterative_deepening(
    state: GameState,
    time_control: TimeControl,
) -> SearchResult:
    """
    Convenience function for iterative deepening search.
    
    Args:
        state: Position to search
        time_control: Time control settings
        
    Returns:
        Search result
    """
    searcher = Searcher()
    return searcher.iterative_deepening(state, time_control)