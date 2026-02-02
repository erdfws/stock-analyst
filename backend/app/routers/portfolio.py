"""
Portfolio & Watchlist API Router
Endpoints for managing user's watchlist and portfolio
"""
from fastapi import APIRouter, HTTPException
from typing import Optional
from pydantic import BaseModel
from app.database import (
    get_watchlist, add_to_watchlist, remove_from_watchlist,
    get_portfolio, add_to_portfolio, remove_from_portfolio, update_portfolio_position
)
from app.services.data_service import data_service

router = APIRouter()


class WatchlistItem(BaseModel):
    stock_code: str
    stock_name: Optional[str] = ""
    market: Optional[str] = "A"
    notes: Optional[str] = ""


class PortfolioItem(BaseModel):
    stock_code: str
    stock_name: Optional[str] = ""
    market: Optional[str] = "A"
    quantity: Optional[int] = 0
    cost_price: Optional[float] = 0
    notes: Optional[str] = ""


class PortfolioUpdate(BaseModel):
    quantity: Optional[int] = None
    cost_price: Optional[float] = None
    notes: Optional[str] = None


# ============ 自选股 API ============

@router.get("/watchlist")
async def list_watchlist():
    """Get user's watchlist with real-time quotes"""
    watchlist = await get_watchlist()
    
    # 获取实时行情
    enriched = []
    for item in watchlist:
        quote = await data_service.get_stock_quote(item["stock_code"])
        enriched.append({
            **item,
            "quote": {
                "price": quote.price if quote else None,
                "change": quote.change if quote else None,
                "change_percent": quote.change_percent if quote else None,
                "name": quote.name if quote else item["stock_name"]
            } if quote else None
        })
    
    return {"watchlist": enriched}


@router.post("/watchlist")
async def add_watchlist_item(item: WatchlistItem):
    """Add a stock to watchlist"""
    # 尝试获取股票信息
    quote = await data_service.get_stock_quote(item.stock_code)
    
    if quote:
        stock_name = quote.name
        market = quote.market.value
    else:
        stock_name = item.stock_name or item.stock_code
        market = item.market
    
    success = await add_to_watchlist(
        stock_code=item.stock_code,
        stock_name=stock_name,
        market=market,
        notes=item.notes
    )
    
    if success:
        return {"message": "添加成功", "stock_name": stock_name}
    else:
        raise HTTPException(status_code=500, detail="添加失败")


@router.delete("/watchlist/{stock_code}")
async def delete_watchlist_item(stock_code: str):
    """Remove a stock from watchlist"""
    await remove_from_watchlist(stock_code)
    return {"message": "删除成功"}


# ============ 持仓 API ============

@router.get("/portfolio")
async def list_portfolio():
    """Get user's portfolio with real-time quotes and P&L"""
    portfolio = await get_portfolio()
    
    enriched = []
    total_cost = 0
    total_value = 0
    
    for item in portfolio:
        quote = await data_service.get_stock_quote(item["stock_code"])
        
        current_price = quote.price if quote else None
        cost_basis = item["quantity"] * item["cost_price"]
        current_value = item["quantity"] * current_price if current_price else None
        pnl = current_value - cost_basis if current_value else None
        pnl_percent = (pnl / cost_basis * 100) if pnl and cost_basis > 0 else None
        
        total_cost += cost_basis
        if current_value:
            total_value += current_value
        
        enriched.append({
            **item,
            "quote": {
                "price": current_price,
                "change": quote.change if quote else None,
                "change_percent": quote.change_percent if quote else None,
                "name": quote.name if quote else item["stock_name"]
            } if quote else None,
            "current_value": current_value,
            "pnl": pnl,
            "pnl_percent": pnl_percent
        })
    
    total_pnl = total_value - total_cost if total_value > 0 else None
    total_pnl_percent = (total_pnl / total_cost * 100) if total_pnl and total_cost > 0 else None
    
    return {
        "portfolio": enriched,
        "summary": {
            "total_cost": total_cost,
            "total_value": total_value,
            "total_pnl": total_pnl,
            "total_pnl_percent": total_pnl_percent
        }
    }


@router.post("/portfolio")
async def add_portfolio_item(item: PortfolioItem):
    """Add a position to portfolio"""
    # 尝试获取股票信息
    quote = await data_service.get_stock_quote(item.stock_code)
    
    if quote:
        stock_name = quote.name
        market = quote.market.value
    else:
        stock_name = item.stock_name or item.stock_code
        market = item.market
    
    success = await add_to_portfolio(
        stock_code=item.stock_code,
        stock_name=stock_name,
        market=market,
        quantity=item.quantity,
        cost_price=item.cost_price,
        notes=item.notes
    )
    
    if success:
        return {"message": "添加成功", "stock_name": stock_name}
    else:
        raise HTTPException(status_code=500, detail="添加失败")


@router.put("/portfolio/{stock_code}")
async def update_portfolio_item(stock_code: str, update: PortfolioUpdate):
    """Update a portfolio position"""
    await update_portfolio_position(
        stock_code=stock_code,
        quantity=update.quantity,
        cost_price=update.cost_price,
        notes=update.notes
    )
    return {"message": "更新成功"}


@router.delete("/portfolio/{stock_code}")
async def delete_portfolio_item(stock_code: str):
    """Remove a position from portfolio"""
    await remove_from_portfolio(stock_code)
    return {"message": "删除成功"}
