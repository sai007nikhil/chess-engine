'use client';

import { useState } from 'react';
import { Color, NewGameRequest } from '@/types/chess';

interface GameSettingsProps {
  onStartGame: (settings: NewGameRequest) => void;
}

export default function GameSettings({ onStartGame }: GameSettingsProps) {
  const [playerColor, setPlayerColor] = useState<Color>('white');
  const [skillLevel, setSkillLevel] = useState(10);
  const [depth, setDepth] = useState(6);
  const [showAdvanced, setShowAdvanced] = useState(false);

  const handleStartGame = () => {
    onStartGame({
      player_color: playerColor,
      engine_settings: {
        skill_level: skillLevel,
        depth: depth,
      },
    });
  };

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6">
      <h2 className="text-2xl font-bold mb-6 text-gray-800 dark:text-white">
        Game Settings
      </h2>

      <div className="space-y-6">
        {/* Player Color */}
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Play as
          </label>
          <div className="grid grid-cols-2 gap-2">
            <button
              onClick={() => setPlayerColor('white')}
              className={`px-4 py-2 rounded font-medium transition-colors ${
                playerColor === 'white'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-300 dark:hover:bg-gray-600'
              }`}
            >
              White
            </button>
            <button
              onClick={() => setPlayerColor('black')}
              className={`px-4 py-2 rounded font-medium transition-colors ${
                playerColor === 'black'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-300 dark:hover:bg-gray-600'
              }`}
            >
              Black
            </button>
          </div>
        </div>

        {/* Skill Level */}
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Engine Skill Level: {skillLevel}
          </label>
          <input
            type="range"
            min="1"
            max="20"
            value={skillLevel}
            onChange={(e) => setSkillLevel(Number(e.target.value))}
            className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer dark:bg-gray-700"
          />
          <div className="flex justify-between text-xs text-gray-500 dark:text-gray-400 mt-1">
            <span>Beginner</span>
            <span>Expert</span>
          </div>
        </div>

        {/* Advanced Settings */}
        <div>
          <button
            onClick={() => setShowAdvanced(!showAdvanced)}
            className="text-sm text-blue-600 dark:text-blue-400 hover:underline"
          >
            {showAdvanced ? 'Hide' : 'Show'} Advanced Settings
          </button>
          
          {showAdvanced && (
            <div className="mt-4 space-y-4 p-4 bg-gray-50 dark:bg-gray-700 rounded">
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                  Search Depth: {depth}
                </label>
                <input
                  type="range"
                  min="1"
                  max="15"
                  value={depth}
                  onChange={(e) => setDepth(Number(e.target.value))}
                  className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer dark:bg-gray-700"
                />
                <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                  Higher depth = stronger play but slower moves
                </p>
              </div>
            </div>
          )}
        </div>

        {/* Start Button */}
        <button
          onClick={handleStartGame}
          className="w-full px-6 py-3 bg-green-600 text-white rounded-lg font-medium hover:bg-green-700 transition-colors"
        >
          Start Game
        </button>
      </div>
    </div>
  );
}