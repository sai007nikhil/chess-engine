# Chess Engine Web UI

A modern web interface for the chess engine built with Next.js 15, React, and TypeScript.

## Features

- 🎮 Interactive chess board with drag-and-drop
- 🤖 Play against the AI engine
- 📊 Real-time game analysis
- 💡 Move hints and suggestions
- 🎯 Adjustable difficulty levels
- 🌓 Dark mode support
- 📱 Responsive design

## Getting Started

### Prerequisites

- Node.js 18+ 
- npm or yarn
- Chess engine backend server running on port 8000

### Installation

```bash
# Install dependencies
npm install

# Run development server
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) to see the app.

### Environment Variables

Create a `.env.local` file:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Tech Stack

- **Framework**: Next.js 15 with App Router
- **UI Library**: React 18
- **Styling**: Tailwind CSS
- **Chess Board**: react-chessboard
- **Chess Logic**: chess.js
- **State Management**: TanStack Query (React Query)
- **API Client**: Axios
- **WebSocket**: Native WebSocket API
- **TypeScript**: Full type safety

## Project Structure

```
src/
├── app/                 # Next.js app router pages
│   ├── layout.tsx      # Root layout
│   ├── page.tsx        # Main game page
│   └── providers.tsx   # React Query provider
├── components/         # React components
│   ├── ChessBoard.tsx  # Chess board component
│   ├── GameInfo.tsx    # Game information panel
│   └── GameSettings.tsx # Game settings form
├── lib/                # Library code
│   └── api.ts          # API client and WebSocket
└── types/              # TypeScript types
    └── chess.ts        # Chess game types
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run start` - Start production server
- `npm run lint` - Run ESLint
- `npm run type-check` - Run TypeScript compiler

## API Integration

The web UI connects to the FastAPI backend server via:
- REST API for game management
- WebSocket for real-time updates

Ensure the backend server is running before starting the web UI:

```bash
# In the project root
make run-server
```

## Deployment

### Production Build

```bash
npm run build
npm run start
```

### Docker

```bash
docker build -t chess-engine-web .
docker run -p 3000:3000 chess-engine-web
```

## Contributing

Please follow the existing code style and ensure all tests pass before submitting a PR.