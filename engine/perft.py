"""Perft (performance test) implementation and utilities."""

from dataclasses import dataclass
from typing import Optional

from engine.make_unmake import make_move, unmake_move
from engine.movegen import generate_legal_moves
from engine.state import GameState


@dataclass
class PerftResult:
    """Result of a perft test."""
    
    nodes: int
    captures: int = 0
    en_passants: int = 0
    castles: int = 0
    promotions: int = 0
    checks: int = 0
    checkmates: int = 0
    time_ms: Optional[float] = None


def perft(state: GameState, depth: int) -> int:
    """Count all leaf nodes at the given depth."""
    if depth == 0:
        return 1
    
    nodes = 0
    moves = generate_legal_moves(state)
    
    for move in moves:
        undo = make_move(state, move)
        nodes += perft(state, depth - 1)
        unmake_move(state, undo)
    
    return nodes


def perft_divide(state: GameState, depth: int) -> dict[str, int]:
    """Perft with breakdown by initial move."""
    results = {}
    moves = generate_legal_moves(state)
    
    for move in moves:
        undo = make_move(state, move)
        count = perft(state, depth - 1) if depth > 1 else 1
        unmake_move(state, undo)
        results[move.to_uci()] = count
    
    return results


def perft_detailed(state: GameState, depth: int) -> PerftResult:
    """Perft with detailed statistics."""
    if depth == 0:
        return PerftResult(nodes=1)
    
    result = PerftResult(nodes=0)
    moves = generate_legal_moves(state)
    
    for move in moves:
        if depth == 1:
            # Count special moves at leaf nodes
            result.nodes += 1
            if move.is_capture():
                result.captures += 1
            if move.is_en_passant():
                result.en_passants += 1
            if move.is_castle():
                result.castles += 1
            if move.is_promotion():
                result.promotions += 1
        else:
            undo = make_move(state, move)
            sub_result = perft_detailed(state, depth - 1)
            unmake_move(state, undo)
            
            result.nodes += sub_result.nodes
            result.captures += sub_result.captures
            result.en_passants += sub_result.en_passants
            result.castles += sub_result.castles
            result.promotions += sub_result.promotions
            result.checks += sub_result.checks
            result.checkmates += sub_result.checkmates
    
    return result


# Standard test positions with known perft values
PERFT_TEST_POSITIONS = [
    {
        "name": "Initial Position",
        "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
        "perft": {
            1: 20,
            2: 400,
            3: 8902,
            4: 197281,
            5: 4865609,
            6: 119060324,
        }
    },
    {
        "name": "Kiwipete",
        "fen": "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1",
        "perft": {
            1: 48,
            2: 2039,
            3: 97862,
            4: 4085603,
            5: 193690690,
        }
    },
    {
        "name": "Position 3",
        "fen": "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1",
        "perft": {
            1: 14,
            2: 191,
            3: 2812,
            4: 43238,
            5: 674624,
            6: 11030083,
        }
    },
    {
        "name": "Position 4",
        "fen": "r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1",
        "perft": {
            1: 6,
            2: 264,
            3: 9467,
            4: 422333,
            5: 15833292,
        }
    },
    {
        "name": "Position 5",
        "fen": "rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8",
        "perft": {
            1: 44,
            2: 1486,
            3: 62379,
            4: 2103487,
            5: 89941194,
        }
    },
    {
        "name": "Position 6",
        "fen": "r4rk1/1pp1qppp/p1np1n2/2b1p1B1/2B1P1b1/P1NP1N2/1PP1QPPP/R4RK1 w - - 0 10",
        "perft": {
            1: 46,
            2: 2079,
            3: 89890,
            4: 3894594,
            5: 164075551,
        }
    },
]


def validate_perft(state: GameState, depth: int, expected: int) -> tuple[bool, int]:
    """Validate perft result against expected value."""
    actual = perft(state, depth)
    return actual == expected, actual


def run_perft_suite(max_depth: int = 3, verbose: bool = True) -> dict[str, dict[int, bool]]:
    """Run the standard perft test suite."""
    results = {}
    
    for position in PERFT_TEST_POSITIONS:
        if verbose:
            print(f"\nTesting: {position['name']}")
            print(f"FEN: {position['fen']}")
        
        state = GameState()
        state.from_fen(position['fen'])
        position_results = {}
        
        for depth in range(1, min(max_depth + 1, max(position['perft'].keys()) + 1)):
            if depth not in position['perft']:
                continue
                
            expected = position['perft'][depth]
            passed, actual = validate_perft(state, depth, expected)
            position_results[depth] = passed
            
            if verbose:
                status = "✓" if passed else "✗"
                print(f"  Depth {depth}: {actual:,} {status} (expected {expected:,})")
        
        results[position['name']] = position_results
    
    return results