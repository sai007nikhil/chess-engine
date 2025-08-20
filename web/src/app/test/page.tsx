'use client';

import TestBoard from '@/components/TestBoard';

export default function TestPage() {
  return (
    <div className="min-h-screen p-8">
      <h1 className="text-2xl font-bold mb-4">Chess Board Test</h1>
      <p className="mb-4">This is a simple test to verify drag and drop works.</p>
      <p className="mb-4">Open the browser console to see debug output.</p>
      <TestBoard />
    </div>
  );
}