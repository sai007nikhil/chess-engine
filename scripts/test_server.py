#!/usr/bin/env python3
"""Simple script to test the FastAPI server."""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_server():
    """Test basic server functionality."""
    
    print("Testing Chess Engine Server...")
    
    # 1. Health check
    print("\n1. Health check...")
    try:
        resp = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"   Status: {resp.status_code}")
        if resp.status_code == 200:
            print(f"   Response: {resp.json()}")
    except Exception as e:
        print(f"   Error: {e}")
        print("   Make sure the server is running: python3 -m uvicorn server.main:app")
        return
    
    # 2. Create new game
    print("\n2. Creating new game...")
    resp = requests.post(f"{BASE_URL}/api/game/new", json={})
    game_data = resp.json()
    game_id = game_data.get("game_id")
    print(f"   Game ID: {game_id}")
    print(f"   Initial moves: {len(game_data.get('legal_moves', []))} legal moves")
    
    # 3. Make a move
    print("\n3. Making move e2e4...")
    resp = requests.post(f"{BASE_URL}/api/game/{game_id}/move", json={"move": "e2e4"})
    move_result = resp.json()
    print(f"   Success: {move_result.get('success')}")
    if move_result.get("engine_move"):
        print(f"   Engine responded: {move_result['engine_move']}")
    
    # 4. Get game state
    print("\n4. Getting game state...")
    resp = requests.get(f"{BASE_URL}/api/game/{game_id}")
    state = resp.json()
    print(f"   Turn: {state.get('turn')}")
    print(f"   Moves played: {state.get('moves')}")
    
    # 5. Analyze position
    print("\n5. Analyzing position...")
    resp = requests.post(f"{BASE_URL}/api/analysis/position", json={
        "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
        "depth": 3
    })
    if resp.status_code == 200:
        analysis = resp.json()
        if analysis.get("lines"):
            line = analysis["lines"][0]
            print(f"   Best move: {line.get('pv', [''])[0] if line.get('pv') else 'N/A'}")
            print(f"   Evaluation: {line.get('score', 0):.2f}")
    
    # 6. Calculate perft
    print("\n6. Running perft(1)...")
    resp = requests.post(f"{BASE_URL}/api/analysis/perft", json={"depth": 1})
    if resp.status_code == 200:
        perft = resp.json()
        print(f"   Nodes: {perft.get('nodes')}")
        print(f"   NPS: {perft.get('nps')}")
    
    print("\n✅ All tests completed!")

if __name__ == "__main__":
    test_server()