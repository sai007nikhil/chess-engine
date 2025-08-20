'use client';

import dynamic from 'next/dynamic';

// Import ChessBoard with no SSR to avoid hydration issues
const ChessBoard = dynamic(() => import('./ChessBoard'), {
  ssr: false,
  loading: () => (
    <div className="aspect-square flex items-center justify-center bg-gray-100 dark:bg-gray-800 rounded">
      <p className="text-gray-500 dark:text-gray-400">Loading chess board...</p>
    </div>
  ),
});

export default ChessBoard;