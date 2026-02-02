"""
Market API Router
Endpoints for market overview and analysis using yfinance
"""
from fastapi import APIRouter, HTTPException
from datetime import datetime
from app.services.data_service import data_service
from app.services.ai_service import ai_service

router = APIRouter()


@router.get("/overview")
async def get_market_overview():
    """Get market overview with major indices"""
    try:
        indices = await data_service.get_market_indices()
        
        return {
            "indices": indices,
            "update_time": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch market overview: {str(e)}")


@router.get("/indices")
async def get_indices():
    """Get major market indices"""
    try:
        indices = await data_service.get_market_indices()
        return {"indices": indices}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch indices: {str(e)}")


@router.get("/analysis")
async def get_market_analysis():
    """Get AI-powered market analysis"""
    try:
        indices = await data_service.get_market_indices()
        
        if not indices:
            return {
                "summary": "无法获取市场数据，请检查网络连接",
                "key_points": [],
                "outlook": "",
                "generated_at": datetime.now().isoformat()
            }
        
        # Format for AI
        indices_data = [
            {
                "name": idx.get("name", ""),
                "price": idx.get("price", 0),
                "change_percent": idx.get("change_percent", 0)
            }
            for idx in indices
        ]
        
        # Get AI analysis
        analysis = await ai_service.analyze_market(indices_data, {}, [])
        
        return {
            "summary": analysis.get("summary", ""),
            "key_points": analysis.get("key_points", []),
            "outlook": analysis.get("outlook", ""),
            "generated_at": datetime.now().isoformat()
        }
    except ValueError as e:
        # API key not configured
        return {
            "summary": "请先在设置页面配置 Google AI API Key",
            "key_points": ["前往设置页面", "输入您的 API Key", "选择模型"],
            "outlook": "配置完成后即可使用 AI 分析功能",
            "generated_at": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate analysis: {str(e)}")
