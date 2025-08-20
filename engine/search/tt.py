"""Transposition table for caching search results."""

from dataclasses import dataclass
from enum import IntEnum
from typing import Optional


class NodeType(IntEnum):
    """Type of node in the search tree."""
    
    EXACT = 0  # PV node - exact score
    LOWER = 1  # Cut node - score is lower bound (beta cutoff)
    UPPER = 2  # All node - score is upper bound (no move exceeded alpha)


@dataclass
class TTEntry:
    """Transposition table entry."""
    
    key: int  # Zobrist hash key
    depth: int  # Search depth
    score: int  # Evaluation score
    node_type: NodeType  # Type of node
    best_move: Optional[int] = None  # Best move encoded as int
    age: int = 0  # Age for replacement


class TranspositionTable:
    """Hash table for storing search results."""
    
    def __init__(self, size_mb: int = 64) -> None:
        """Initialize transposition table with given size in MB."""
        # Each entry is roughly 32 bytes
        entry_size = 32
        self.size = (size_mb * 1024 * 1024) // entry_size
        self.table: list[Optional[TTEntry]] = [None] * self.size
        self.generation = 0
        self.hits = 0
        self.stores = 0
        
    def clear(self) -> None:
        """Clear the transposition table."""
        self.table = [None] * self.size
        self.generation = 0
        self.hits = 0
        self.stores = 0
        
    def new_search(self) -> None:
        """Mark the start of a new search (increment generation)."""
        self.generation += 1
        
    def probe(self, key: int) -> Optional[TTEntry]:
        """Look up a position in the table."""
        index = key % self.size
        entry = self.table[index]
        
        if entry and entry.key == key:
            self.hits += 1
            return entry
        
        return None
        
    def store(
        self,
        key: int,
        depth: int,
        score: int,
        node_type: NodeType,
        best_move: Optional[int] = None,
    ) -> None:
        """Store a position in the table."""
        index = key % self.size
        existing = self.table[index]
        
        # Replacement strategy: always replace if empty, or use depth-preferred
        if existing is None or self._should_replace(existing, depth):
            self.table[index] = TTEntry(
                key=key,
                depth=depth,
                score=score,
                node_type=node_type,
                best_move=best_move,
                age=self.generation,
            )
            self.stores += 1
            
    def _should_replace(self, existing: TTEntry, new_depth: int) -> bool:
        """Determine if an existing entry should be replaced."""
        # Replace if:
        # 1. Entry is from old generation and new depth is greater
        # 2. New depth is significantly greater (2+ plies)
        if existing.age < self.generation and new_depth >= existing.depth:
            return True
        if new_depth >= existing.depth + 2:
            return True
        return False
        
    def get_stats(self) -> dict[str, int]:
        """Get statistics about table usage."""
        filled = sum(1 for entry in self.table if entry is not None)
        return {
            "size": self.size,
            "filled": filled,
            "fill_rate": filled / self.size if self.size > 0 else 0,
            "hits": self.hits,
            "stores": self.stores,
            "hit_rate": self.hits / (self.hits + self.stores) if (self.hits + self.stores) > 0 else 0,
        }