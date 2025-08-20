"""Time management for chess engine search."""

import time
from dataclasses import dataclass
from typing import Optional


@dataclass
class TimeControl:
    """Time control settings for a game."""
    
    wtime: Optional[int] = None  # White time in ms
    btime: Optional[int] = None  # Black time in ms
    winc: Optional[int] = None   # White increment in ms
    binc: Optional[int] = None   # Black increment in ms
    movestogo: Optional[int] = None  # Moves to time control
    movetime: Optional[int] = None   # Fixed time per move in ms
    depth: Optional[int] = None      # Fixed depth
    nodes: Optional[int] = None      # Fixed node count
    infinite: bool = False            # Infinite analysis


class TimeManager:
    """Manages time allocation for search."""
    
    def __init__(self) -> None:
        """Initialize time manager."""
        self.start_time = 0.0
        self.allocated_time = 0
        self.hard_limit = 0
        self.soft_limit = 0
        self.check_frequency = 1024  # Check time every N nodes
        self.nodes_searched = 0
        
    def start_search(self, tc: TimeControl, is_white: bool) -> None:
        """Initialize time management for a new search."""
        self.start_time = time.perf_counter()
        self.nodes_searched = 0
        
        # Infinite analysis - no time limit
        if tc.infinite:
            self.allocated_time = float('inf')
            self.hard_limit = float('inf')
            self.soft_limit = float('inf')
            return
            
        # Fixed move time
        if tc.movetime:
            self.allocated_time = tc.movetime
            self.hard_limit = tc.movetime
            self.soft_limit = tc.movetime * 0.8
            return
            
        # Fixed depth or nodes - no time limit
        if tc.depth or tc.nodes:
            self.allocated_time = float('inf')
            self.hard_limit = float('inf')
            self.soft_limit = float('inf')
            return
            
        # Tournament time control
        my_time = tc.wtime if is_white else tc.btime
        my_inc = tc.winc if is_white else tc.binc
        
        if my_time is None:
            # No time control specified
            self.allocated_time = 5000  # Default 5 seconds
            self.hard_limit = 5000
            self.soft_limit = 4000
            return
            
        # Calculate time allocation
        moves_left = tc.movestogo if tc.movestogo else 30  # Assume 30 moves left
        
        # Basic time allocation: time_left / moves_left + increment * 0.8
        base_time = my_time // moves_left
        if my_inc:
            base_time += int(my_inc * 0.8)
            
        # Don't use more than 10% of remaining time on one move
        max_time = my_time // 10
        
        self.allocated_time = min(base_time, max_time)
        self.soft_limit = self.allocated_time
        self.hard_limit = min(self.allocated_time * 3, my_time // 2)  # Emergency limit
        
    def should_stop(self, depth: int, score_stable: bool = False) -> bool:
        """Check if search should stop."""
        elapsed = self.elapsed_ms()
        
        # Hard limit always stops
        if elapsed >= self.hard_limit:
            return True
            
        # Soft limit - can continue if score is not stable or depth is low
        if elapsed >= self.soft_limit:
            if score_stable or depth >= 10:
                return True
                
        return False
        
    def elapsed_ms(self) -> int:
        """Get elapsed time in milliseconds."""
        return int((time.perf_counter() - self.start_time) * 1000)
        
    def should_check_time(self) -> bool:
        """Check if it's time to check the clock."""
        self.nodes_searched += 1
        return self.nodes_searched % self.check_frequency == 0
        
    def get_nps(self) -> int:
        """Get nodes per second."""
        elapsed_s = time.perf_counter() - self.start_time
        if elapsed_s <= 0:
            return 0
        return int(self.nodes_searched / elapsed_s)