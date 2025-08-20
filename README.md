# Chess Engine

A production-ready chess engine with web interface, featuring bitboard-based move generation, alpha-beta search with transposition tables, and a modern React-based UI.

## Features

- **High-Performance Engine**: Bitboard representation with efficient move generation
- **Advanced Search**: Alpha-beta pruning with quiescence search and transposition tables
- **UCI Compatible**: Works with standard chess GUIs
- **Web Interface**: Modern React/Next.js frontend with real-time play
- **REST & WebSocket API**: FastAPI backend for integration
- **Production Ready**: Docker support, comprehensive testing, and observability

## Quick Start

### Prerequisites

- Python 3.11+
- Poetry (for Python dependency management)
- Node.js 18+ (for web UI)
- Docker (optional, for containerized deployment)

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/chess-engine.git
cd chess-engine
```

2. Install Python dependencies:
```bash
make setup
poetry shell  # Activate virtual environment
```

3. Run tests to verify setup:
```bash
make test
```

### Running the Engine

#### CLI Mode
Play against the engine in your terminal:
```bash
make run-cli
```

#### UCI Mode
For use with chess GUIs:
```bash
python -m engine.uci
```

#### Web Server
Start the FastAPI backend:
```bash
make run-server
```

Then open http://localhost:8000 in your browser.

## Development

### Project Structure

```
chess-engine/
├── engine/          # Core chess engine
│   ├── bitboards.py # Bitboard utilities
│   ├── state.py     # Game state representation
│   ├── movegen.py   # Move generation
│   ├── eval.py      # Position evaluation
│   └── search/      # Search algorithms
├── server/          # FastAPI backend
├── web/            # Next.js frontend
├── tests/          # Test suite
└── scripts/        # Utility scripts
```

### Common Commands

```bash
make lint       # Run linting
make format     # Format code
make typecheck  # Type checking
make test       # Run tests
make all        # Run all checks
make perft      # Run perft validation
make bench      # Performance benchmarks
```

### Testing

The project includes comprehensive testing:

- **Unit tests**: Component-level testing
- **Perft tests**: Move generation validation
- **Integration tests**: API and system testing
- **Performance tests**: Regression testing

Run specific test categories:
```bash
pytest tests/test_perft.py -v     # Perft tests only
pytest tests/test_engine.py -v    # Engine tests
pytest tests/test_server.py -v    # Server tests
```

## Architecture

### Engine Core

The engine uses bitboard representation (64-bit integers) for efficient board manipulation:

- **12 bitboards** for piece positions (6 piece types × 2 colors)
- **Zobrist hashing** for position identification
- **Make/unmake** with reversible move stack
- **Magic bitboards** for sliding piece attacks

### Search Algorithm

- **Iterative deepening** with aspiration windows
- **Alpha-beta pruning** with move ordering
- **Quiescence search** to avoid horizon effects
- **Transposition table** with depth-preferred replacement
- **Time management** for tournament play

### Evaluation

Position evaluation considers:
- Material balance
- Piece-square tables
- Pawn structure
- King safety
- Piece mobility

## Performance

Target performance metrics:
- Move generation: < 10ms per position
- Evaluation: < 200μs per position
- Search: > 100K nodes/second
- API latency: < 300ms p95

## Deployment

### Docker

Build and run with Docker:
```bash
docker compose up
```

Individual services:
```bash
docker build -f Dockerfile.engine -t chess-engine .
docker build -f Dockerfile.server -t chess-server .
docker build -f Dockerfile.web -t chess-web .
```

### Cloud Deployment

The application is designed for deployment on:
- Google Cloud Run
- Kubernetes
- Any container platform

See deployment documentation for detailed instructions.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Acknowledgments

- Chess programming wiki for algorithms and techniques
- Stockfish team for inspiration on engine architecture
- React-chessboard for the UI component