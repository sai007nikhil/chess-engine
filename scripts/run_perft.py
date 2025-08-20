#!/usr/bin/env python3
"""Run perft tests to validate move generation."""

import argparse
import sys
import time
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from engine.perft import (
    PERFT_TEST_POSITIONS,
    perft,
    perft_detailed,
    perft_divide,
    run_perft_suite,
)
from engine.state import GameState


def main() -> None:
    """Main entry point for perft runner."""
    parser = argparse.ArgumentParser(description="Run perft tests for chess engine")
    parser.add_argument(
        "--depth",
        type=int,
        default=3,
        help="Maximum depth to test (default: 3)",
    )
    parser.add_argument(
        "--position",
        type=str,
        help="Test specific position by name or FEN",
    )
    parser.add_argument(
        "--divide",
        action="store_true",
        help="Show perft divide (breakdown by move)",
    )
    parser.add_argument(
        "--detailed",
        action="store_true",
        help="Show detailed statistics",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Minimal output",
    )
    
    args = parser.parse_args()
    
    if args.position:
        # Test specific position
        state = GameState()
        
        # Check if it's a named position
        position_data = None
        for pos in PERFT_TEST_POSITIONS:
            if pos["name"].lower() == args.position.lower():
                position_data = pos
                state.from_fen(pos["fen"])
                break
        
        if not position_data:
            # Assume it's a FEN string
            try:
                state.from_fen(args.position)
            except Exception as e:
                print(f"Error parsing FEN: {e}")
                sys.exit(1)
        
        if not args.quiet:
            print(f"Position: {args.position}")
            print(f"FEN: {state.to_fen()}")
            print()
        
        if args.divide:
            # Show perft divide
            start_time = time.perf_counter()
            results = perft_divide(state, args.depth)
            elapsed = time.perf_counter() - start_time
            
            total = sum(results.values())
            for move, count in sorted(results.items()):
                print(f"{move}: {count:,}")
            print(f"\nTotal: {total:,}")
            print(f"Time: {elapsed:.3f}s")
            
        elif args.detailed:
            # Show detailed statistics
            start_time = time.perf_counter()
            result = perft_detailed(state, args.depth)
            elapsed = time.perf_counter() - start_time
            
            print(f"Nodes:      {result.nodes:,}")
            print(f"Captures:   {result.captures:,}")
            print(f"En passant: {result.en_passants:,}")
            print(f"Castles:    {result.castles:,}")
            print(f"Promotions: {result.promotions:,}")
            print(f"Time:       {elapsed:.3f}s")
            if result.nodes > 0:
                print(f"NPS:        {int(result.nodes / elapsed):,}")
                
        else:
            # Standard perft
            for depth in range(1, args.depth + 1):
                start_time = time.perf_counter()
                nodes = perft(state, depth)
                elapsed = time.perf_counter() - start_time
                
                expected = ""
                if position_data and depth in position_data["perft"]:
                    exp_nodes = position_data["perft"][depth]
                    if nodes == exp_nodes:
                        expected = f" ✓"
                    else:
                        expected = f" ✗ (expected {exp_nodes:,})"
                
                if not args.quiet:
                    print(f"Depth {depth}: {nodes:,} nodes in {elapsed:.3f}s{expected}")
                elif not expected or "✗" in expected:
                    print(f"Depth {depth}: {nodes:,}{expected}")
    
    else:
        # Run full test suite
        if not args.quiet:
            print("Running perft test suite...")
            print("=" * 60)
        
        start_time = time.perf_counter()
        results = run_perft_suite(max_depth=args.depth, verbose=not args.quiet)
        elapsed = time.perf_counter() - start_time
        
        # Summary
        total_tests = 0
        passed_tests = 0
        for position_name, position_results in results.items():
            for depth, passed in position_results.items():
                total_tests += 1
                if passed:
                    passed_tests += 1
        
        if not args.quiet:
            print("\n" + "=" * 60)
        
        print(f"Results: {passed_tests}/{total_tests} tests passed")
        print(f"Time: {elapsed:.2f}s")
        
        if passed_tests < total_tests:
            sys.exit(1)


if __name__ == "__main__":
    main()