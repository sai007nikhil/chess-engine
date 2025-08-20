"""Tests for FastAPI server."""

import json
import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch

from server.main import app
from server.engine_pool import EnginePool, EngineInstance
from server.models import GameStatus, Color


@pytest.fixture
def client():
    """Create test client."""
    # Create mock engine pool
    app.state.engine_pool = EnginePool(max_engines=5)
    
    with TestClient(app) as client:
        yield client


@pytest.fixture
def mock_engine_pool():
    """Create mock engine pool."""
    pool = MagicMock(spec=EnginePool)
    pool.is_healthy.return_value = True
    pool.active_count.return_value = 2
    pool.available_count.return_value = 3
    pool.max_engines = 5
    return pool


class TestHealthEndpoints:
    """Test health check endpoints."""
    
    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "chess-engine"
        assert "version" in data
    
    def test_health_endpoint(self, client):
        """Test health endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "engines" in data
        assert data["engines"]["max"] == 10  # Default max_engines in main.py


class TestGameEndpoints:
    """Test game management endpoints."""
    
    def test_create_new_game(self, client):
        """Test creating a new game."""
        response = client.post("/api/game/new", json={})
        assert response.status_code == 200
        
        data = response.json()
        assert "game_id" in data
        assert data["status"] == "in_progress"
        assert data["turn"] == "white"
        assert len(data["legal_moves"]) == 20  # Initial position has 20 moves
    
    def test_create_game_with_fen(self, client):
        """Test creating game with custom FEN."""
        response = client.post("/api/game/new", json={
            "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1"
        })
        assert response.status_code == 200
        
        data = response.json()
        assert data["turn"] == "black"
        assert "e2e4" in data["moves"] or len(data["moves"]) == 0
    
    def test_get_game_state(self, client):
        """Test getting game state."""
        # Create game first
        create_response = client.post("/api/game/new", json={})
        game_id = create_response.json()["game_id"]
        
        # Get game state
        response = client.get(f"/api/game/{game_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["game_id"] == game_id
        assert data["status"] == "in_progress"
    
    def test_get_nonexistent_game(self, client):
        """Test getting non-existent game."""
        response = client.get("/api/game/nonexistent")
        assert response.status_code == 404
    
    def test_make_move(self, client):
        """Test making a move."""
        # Create game
        create_response = client.post("/api/game/new", json={
            "player_color": "white"
        })
        game_id = create_response.json()["game_id"]
        
        # Make move
        response = client.post(f"/api/game/{game_id}/move", json={
            "move": "e2e4"
        })
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert data["game_state"]["turn"] == "white"  # After both moves
        assert data["engine_move"] is not None
    
    def test_invalid_move(self, client):
        """Test making invalid move."""
        # Create game
        create_response = client.post("/api/game/new", json={})
        game_id = create_response.json()["game_id"]
        
        # Make invalid move
        response = client.post(f"/api/game/{game_id}/move", json={
            "move": "e2e5"  # Invalid pawn move
        })
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is False
        assert "error" in data
    
    def test_delete_game(self, client):
        """Test deleting a game."""
        # Create game
        create_response = client.post("/api/game/new", json={})
        game_id = create_response.json()["game_id"]
        
        # Delete game
        response = client.delete(f"/api/game/{game_id}")
        assert response.status_code == 200
        
        # Try to get deleted game
        response = client.get(f"/api/game/{game_id}")
        assert response.status_code == 404


class TestAnalysisEndpoints:
    """Test analysis endpoints."""
    
    def test_analyze_position(self, client):
        """Test position analysis."""
        response = client.post("/api/analysis/position", json={
            "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
            "depth": 2  # Reduced depth for faster tests
        })
        assert response.status_code == 200
        
        data = response.json()
        assert "lines" in data
        assert len(data["lines"]) > 0
        assert data["is_checkmate"] is False
        assert data["is_stalemate"] is False
        assert len(data["legal_moves"]) == 20
    
    def test_analyze_checkmate_position(self, client):
        """Test analyzing checkmate position."""
        # Fool's mate position
        response = client.post("/api/analysis/position", json={
            "fen": "rnbqkbnr/pppp1ppp/8/4p3/6P1/5P2/PPPPP2P/RNBQKBNR b KQkq - 0 2"
        })
        assert response.status_code == 200
        
        data = response.json()
        # Position is not yet checkmate - black can deliver it
        assert data["is_checkmate"] is False
        assert "d8h4" in data["legal_moves"]  # Checkmate move
    
    def test_evaluate_position(self, client):
        """Test static evaluation."""
        response = client.get("/api/analysis/evaluate/rnbqkbnr_pppppppp_8_8_8_8_PPPPPPPP_RNBQKBNR w KQkq - 0 1")
        assert response.status_code == 200
        
        data = response.json()
        assert "evaluation" in data
        assert abs(data["evaluation"]) < 1.0  # Initial position should be roughly equal
    
    def test_perft_calculation(self, client):
        """Test perft calculation."""
        response = client.post("/api/analysis/perft", json={
            "depth": 3
        })
        assert response.status_code == 200
        
        data = response.json()
        assert data["depth"] == 3
        assert data["nodes"] == 8902  # Known perft(3) for initial position
        assert "nps" in data
    
    def test_perft_with_breakdown(self, client):
        """Test perft with move breakdown."""
        response = client.post("/api/analysis/perft", json={
            "depth": 1
        })
        assert response.status_code == 200
        
        data = response.json()
        assert data["nodes"] == 20
        # Breakdown should have 20 moves
        if data["breakdown"]:
            assert len(data["breakdown"]) == 20


class TestEnginePool:
    """Test engine pool management."""
    
    def test_create_game_instance(self):
        """Test creating game instance."""
        pool = EnginePool(max_engines=5)
        game_id = pool.create_game()
        
        assert game_id is not None
        assert pool.active_count() == 1
        assert pool.available_count() == 4
    
    def test_get_game_instance(self):
        """Test getting game instance."""
        pool = EnginePool()
        game_id = pool.create_game()
        
        instance = pool.get_game(game_id)
        assert instance is not None
        assert instance.game_id == game_id
    
    def test_make_move_in_pool(self):
        """Test making move through pool."""
        pool = EnginePool()
        game_id = pool.create_game()
        
        success, error = pool.make_move(game_id, "e2e4")
        assert success is True
        assert error is None
        
        # Check move was made
        instance = pool.get_game(game_id)
        assert "e2e4" in instance.moves
    
    def test_get_legal_moves(self):
        """Test getting legal moves."""
        pool = EnginePool()
        game_id = pool.create_game()
        
        moves = pool.get_legal_moves(game_id)
        assert len(moves) == 20  # Initial position
        assert "e2e4" in moves
        assert "g1f3" in moves
    
    def test_max_engines_limit(self):
        """Test max engines limit."""
        pool = EnginePool(max_engines=2)
        
        # Create max engines
        game1 = pool.create_game()
        game2 = pool.create_game()
        
        assert pool.active_count() == 2
        
        # Creating another should remove oldest
        game3 = pool.create_game()
        assert pool.active_count() == 2
        assert pool.get_game(game1) is None  # Oldest was removed
        assert pool.get_game(game3) is not None
    
    def test_delete_game(self):
        """Test deleting game."""
        pool = EnginePool()
        game_id = pool.create_game()
        
        assert pool.delete_game(game_id) is True
        assert pool.get_game(game_id) is None
        assert pool.active_count() == 0


class TestWebSocket:
    """Test WebSocket endpoints."""
    
    def test_websocket_connection(self, client):
        """Test WebSocket connection."""
        # Create game first
        response = client.post("/api/game/new", json={})
        game_id = response.json()["game_id"]
        
        with client.websocket_connect(f"/ws/game/{game_id}") as websocket:
            # Should receive initial game state
            data = websocket.receive_json()
            assert data["type"] == "game_state"
            assert "fen" in data["data"]
    
    def test_websocket_move(self, client):
        """Test making move via WebSocket."""
        # Create game
        response = client.post("/api/game/new", json={})
        game_id = response.json()["game_id"]
        
        with client.websocket_connect(f"/ws/game/{game_id}") as websocket:
            # Receive initial state
            websocket.receive_json()
            
            # Send move command
            websocket.send_json({
                "command": "move",
                "data": {"move": "e2e4"}
            })
            
            # Receive move response
            data = websocket.receive_json()
            assert data["type"] == "move_made"
            assert data["data"]["player_move"] == "e2e4"