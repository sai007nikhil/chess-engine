#!/usr/bin/env python3
"""Integration test to verify the chess engine is working."""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_integration():
    """Test basic chess engine functionality."""
    
    print("🧪 Testing Chess Engine Integration...")
    print("=" * 50)
    
    # 1. Check health
    print("\n1️⃣  Checking server health...")
    resp = requests.get(f"{BASE_URL}/health")
    assert resp.status_code == 200
    health = resp.json()
    print(f"   ✅ Server is {health['status']}")
    print(f"   📊 Active engines: {health['engines']['active']}/{health['engines']['max']}")
    
    # 2. Create a new game
    print("\n2️⃣  Creating new game...")
    resp = requests.post(f"{BASE_URL}/api/game/new", json={
        "player_color": "white",
        "engine_settings": {
            "depth": 4,
            "skill_level": 10
        }
    })
    assert resp.status_code == 200
    game = resp.json()
    game_id = game["game_id"]
    print(f"   ✅ Game created: {game_id}")
    print(f"   📋 Legal moves: {len(game['legal_moves'])} available")
    
    # 3. Make a move
    print("\n3️⃣  Making move e2e4...")
    resp = requests.post(f"{BASE_URL}/api/game/{game_id}/move", json={
        "move": "e2e4"
    })
    assert resp.status_code == 200
    result = resp.json()
    assert result["success"]
    print(f"   ✅ Move successful")
    if result.get("engine_move"):
        print(f"   🤖 Engine responded: {result['engine_move']}")
    
    # 4. Get game state
    print("\n4️⃣  Getting game state...")
    resp = requests.get(f"{BASE_URL}/api/game/{game_id}")
    assert resp.status_code == 200
    state = resp.json()
    print(f"   📍 Turn: {state['turn']}")
    print(f"   📝 Moves played: {state['moves']}")
    print(f"   🎯 Status: {state['status']}")
    
    # 5. Analyze position
    print("\n5️⃣  Analyzing position...")
    resp = requests.post(f"{BASE_URL}/api/analysis/position", json={
        "fen": state["fen"],
        "depth": 5
    })
    assert resp.status_code == 200
    analysis = resp.json()
    if analysis["lines"]:
        best_line = analysis["lines"][0]
        print(f"   🔍 Best continuation: {' '.join(best_line['pv'][:3])}")
        print(f"   📊 Evaluation: {best_line['score']:.2f}")
    
    # 6. Run perft test
    print("\n6️⃣  Running perft(1)...")
    resp = requests.post(f"{BASE_URL}/api/analysis/perft", json={
        "depth": 1
    })
    assert resp.status_code == 200
    perft = resp.json()
    print(f"   🔢 Nodes: {perft['nodes']}")
    print(f"   ⚡ Speed: {perft['nps']:,} nps")
    
    # 7. Clean up
    print("\n7️⃣  Cleaning up...")
    resp = requests.delete(f"{BASE_URL}/api/game/{game_id}")
    assert resp.status_code == 200
    print(f"   ✅ Game deleted")
    
    print("\n" + "=" * 50)
    print("✨ All tests passed! Chess engine is working correctly.")
    print("\n📱 You can now access the web UI at http://localhost:3000")
    print("   Run: make run-web")

if __name__ == "__main__":
    try:
        test_integration()
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure it's running:")
        print("   Run: make run-server")
        exit(1)
    except AssertionError as e:
        print(f"❌ Test failed: {e}")
        exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        exit(1)