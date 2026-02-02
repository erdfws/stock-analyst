"""
Stock Analyst - FastAPI Application Entry Point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os

from app.routers import market, stock, settings as settings_router, portfolio
from app.database import init_db
from config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup"""
    os.makedirs("data", exist_ok=True)
    await init_db()
    yield

app = FastAPI(
    title=settings.app_name,
    description="股票智能分析助手 - 提供市场分析、买卖建议和 AI 智能分析",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(market.router, prefix="/api/market", tags=["Market"])
app.include_router(stock.router, prefix="/api/stock", tags=["Stock"])
app.include_router(settings_router.router, prefix="/api/settings", tags=["Settings"])
app.include_router(portfolio.router, prefix="/api", tags=["Portfolio"])

@app.get("/")
async def root():
    return {"message": "Stock Analyst API", "version": "1.0.0"}

@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}
