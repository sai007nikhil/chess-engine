"""Tests for perft functionality."""

import pytest

from engine.perft import perft, perft_detailed, perft_divide, validate_perft
from engine.state import GameState, create_initial_position


class TestPerft:
    """Test perft functions."""

    def test_perft_initial_position_depth_1(self) -> None:
        """Test perft on initial position at depth 1."""
        state = create_initial_position()
        assert perft(state, 1) == 20

    def test_perft_initial_position_depth_2(self) -> None:
        """Test perft on initial position at depth 2."""
        state = create_initial_position()
        assert perft(state, 2) == 400

    def test_perft_initial_position_depth_3(self) -> None:
        """Test perft on initial position at depth 3."""
        state = create_initial_position()
        assert perft(state, 3) == 8902

    def test_perft_divide(self) -> None:
        """Test perft divide functionality."""
        state = create_initial_position()
        results = perft_divide(state, 1)
        
        # Should have 20 moves
        assert len(results) == 20
        
        # Each move at depth 1 should have count 1
        for move, count in results.items():
            assert count == 1
        
        # Test depth 2
        results = perft_divide(state, 2)
        total = sum(results.values())
        assert total == 400

    def test_perft_detailed(self) -> None:
        """Test detailed perft statistics."""
        state = create_initial_position()
        result = perft_detailed(state, 1)
        
        assert result.nodes == 20
        assert result.captures == 0
        assert result.en_passants == 0
        assert result.castles == 0
        assert result.promotions == 0

    def test_perft_position_3(self) -> None:
        """Test perft on position 3 (endgame position)."""
        state = GameState()
        state.from_fen("8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1")
        
        assert perft(state, 1) == 14
        assert perft(state, 2) == 191
        assert perft(state, 3) == 2812

    def test_perft_position_with_en_passant(self) -> None:
        """Test perft with en passant possible."""
        state = GameState()
        # Position after 1.e4 e6 2.e5 d5
        state.from_fen("rnbqkbnr/ppp2ppp/4p3/3pP3/8/8/PPPP1PPP/RNBQKBNR w KQkq d6 0 3")
        
        # Should include en passant capture
        moves = list(perft_divide(state, 1).keys())
        assert "e5d6" in moves

    def test_perft_position_with_promotion(self) -> None:
        """Test perft with pawn promotion."""
        state = GameState()
        state.from_fen("8/P7/8/8/8/8/8/8 w - - 0 1")
        
        # 4 promotion choices
        assert perft(state, 1) == 4
        
        result = perft_detailed(state, 1)
        assert result.promotions == 4

    def test_validate_perft(self) -> None:
        """Test perft validation function."""
        state = create_initial_position()
        
        # Should pass
        passed, actual = validate_perft(state, 1, 20)
        assert passed
        assert actual == 20
        
        # Should fail
        passed, actual = validate_perft(state, 1, 21)
        assert not passed
        assert actual == 20