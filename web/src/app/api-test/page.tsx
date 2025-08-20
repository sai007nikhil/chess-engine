'use client';

import { useState } from 'react';

export default function ApiTest() {
  const [status, setStatus] = useState('');
  const [gameId, setGameId] = useState('');

  const testCreateGame = async () => {
    setStatus('Creating game...');
    try {
      const response = await fetch('http://localhost:8000/api/game/new', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          player_color: 'white',
          engine_settings: { depth: 3 }
        })
      });
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      setStatus('Game created successfully!');
      setGameId(data.game_id);
      console.log('Game created:', data);
    } catch (error) {
      setStatus(`Error: ${error}`);
      console.error('Error:', error);
    }
  };

  const testMakeMove = async () => {
    if (!gameId) {
      setStatus('Create a game first!');
      return;
    }
    
    setStatus('Making move...');
    try {
      const response = await fetch(`http://localhost:8000/api/game/${gameId}/move`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ move: 'e2e4' })
      });
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      setStatus('Move made successfully!');
      console.log('Move response:', data);
    } catch (error) {
      setStatus(`Error: ${error}`);
      console.error('Error:', error);
    }
  };

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold mb-4">API Connection Test</h1>
      
      <div className="space-y-4">
        <button 
          onClick={testCreateGame}
          className="px-4 py-2 bg-blue-500 text-white rounded"
        >
          Test Create Game
        </button>
        
        <button 
          onClick={testMakeMove}
          className="px-4 py-2 bg-green-500 text-white rounded ml-4"
        >
          Test Make Move (e2e4)
        </button>
      </div>
      
      <div className="mt-4">
        <p>Status: {status}</p>
        {gameId && <p>Game ID: {gameId}</p>}
      </div>
      
      <div className="mt-8 p-4 bg-gray-100 rounded">
        <p className="font-bold">Instructions:</p>
        <ol className="list-decimal list-inside">
          <li>Open browser console (F12)</li>
          <li>Click "Test Create Game"</li>
          <li>If successful, click "Test Make Move"</li>
          <li>Check console for detailed output</li>
        </ol>
      </div>
    </div>
  );
}