"""FastAPI server for chess engine."""

import logging
from contextlib import asynccontextmanager
from typing import Dict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from server.engine_pool import EnginePool
from server.routers import game, analysis, ws
from server.models import HealthResponse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Global engine pool
engine_pool: EnginePool = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle."""
    global engine_pool
    
    # Startup
    logger.info("Starting chess engine server...")
    engine_pool = EnginePool(max_engines=10)
    app.state.engine_pool = engine_pool
    
    yield
    
    # Shutdown
    logger.info("Shutting down chess engine server...")
    engine_pool.cleanup()


# Create FastAPI app
app = FastAPI(
    title="Chess Engine API",
    description="RESTful API and WebSocket server for chess engine",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(game.router, prefix="/api/game", tags=["game"])
app.include_router(analysis.router, prefix="/api/analysis", tags=["analysis"])
app.include_router(ws.router, prefix="/ws", tags=["websocket"])


@app.get("/", response_model=HealthResponse)
async def root() -> Dict:
    """Root endpoint - health check."""
    return {
        "status": "healthy",
        "service": "chess-engine",
        "version": "1.0.0"
    }


@app.get("/health", response_model=HealthResponse)
async def health() -> Dict:
    """Health check endpoint."""
    global engine_pool
    
    # Check if engine pool is healthy
    pool_status = "healthy" if engine_pool and engine_pool.is_healthy() else "unhealthy"
    
    return {
        "status": pool_status,
        "service": "chess-engine",
        "version": "1.0.0",
        "engines": {
            "active": engine_pool.active_count() if engine_pool else 0,
            "available": engine_pool.available_count() if engine_pool else 0,
            "max": engine_pool.max_engines if engine_pool else 0
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)