"""
Stock API Router
Endpoints for individual stock analysis
"""
from fastapi import APIRouter, HTTPException, Path
from datetime import datetime
from typing import Optional, List
import json
from app.services.data_service import data_service
from app.services.indicator_service import indicator_service
from app.services.ai_service import ai_service
from app.database import save_analysis_history, get_analysis_history, get_history_detail, delete_analysis_history, clear_all_history
from app.models.schemas import (
    StockQuote, TechnicalIndicators, StockMoneyFlow,
    StockAnalysisResult, PillarAnalysis, FinalVerdict
)
# 深度分析相关导入
from app.services.deep_analysis_service import (
    value_calculator,
    quality_analyzer,
    technical_pattern_analyzer
)
from app.services.deep_analysis_ai_service import deep_analysis_ai_service
from app.services.news_service import news_service

router = APIRouter()

@router.get("/{code}/quote", response_model=StockQuote)
async def get_stock_quote(code: str = Path(..., description="Stock code")):
    """Get real-time stock quote"""
    quote = await data_service.get_stock_quote(code)
    if not quote:
        raise HTTPException(status_code=404, detail=f"Stock {code} not found")
    return quote

@router.get("/{code}/indicators", response_model=TechnicalIndicators)
async def get_stock_indicators(code: str = Path(..., description="Stock code")):
    """Get technical indicators for a stock"""
    # Get historical data
    history = await data_service.get_stock_history(code)
    if history is None or history.empty:
        raise HTTPException(status_code=404, detail=f"No historical data for {code}")
    
    # Calculate indicators
    indicators = indicator_service.calculate_all(history)
    if not indicators:
        raise HTTPException(status_code=500, detail="Failed to calculate indicators")
    
    return indicators

@router.get("/{code}/moneyflow", response_model=StockMoneyFlow)
async def get_stock_money_flow(code: str = Path(..., description="Stock code")):
    """Get money flow data for a stock"""
    money_flow = await data_service.get_stock_money_flow(code)
    if not money_flow:
        raise HTTPException(status_code=404, detail=f"No money flow data for {code}")
    return money_flow

def generate_rule_based_analysis(quote: StockQuote, indicators: TechnicalIndicators, money_flow: Optional[StockMoneyFlow]) -> tuple:
    """Generate rule-based analysis when AI is not available"""
    
    # Analyze technicals
    ma_trend = "bullish" if quote.price > indicators.ma20 else "bearish"
    macd_signal = "bullish" if indicators.macd > indicators.macd_signal else "bearish"
    rsi_status = "超买" if indicators.rsi > 70 else ("超卖" if indicators.rsi < 30 else "中性")
    
    # Calculate scores
    technical_score = 0
    if quote.price > indicators.ma20:
        technical_score += 1
    if indicators.macd > indicators.macd_signal:
        technical_score += 1
    if 30 < indicators.rsi < 70:
        technical_score += 1
    if indicators.kdj_k > indicators.kdj_d:
        technical_score += 1
    
    # Money flow analysis
    flow_trend = "无数据"
    if money_flow:
        if money_flow.main_net_inflow_today > 0 and money_flow.main_net_inflow_5d > 0:
            flow_trend = "持续流入"
            technical_score += 1
        elif money_flow.main_net_inflow_today < 0 and money_flow.main_net_inflow_5d < 0:
            flow_trend = "持续流出"
            technical_score -= 1
        else:
            flow_trend = "资金震荡"
    
    # Generate pillar analysis text
    pillars = PillarAnalysis(
        accounting="需要 AI API Key 进行深度财务分析。当前基于数值指标: 股价 {} 相对于 MA20 {} 处于{}趋势。".format(
            quote.price, indicators.ma20, "上升" if quote.price > indicators.ma20 else "下降"
        ),
        market="技术面: MACD {}, RSI {:.1f} ({}), KDJ: K={:.1f}/D={:.1f}/J={:.1f}。总体趋势: {}".format(
            "金叉" if indicators.macd > indicators.macd_signal else "死叉",
            indicators.rsi, rsi_status,
            indicators.kdj_k, indicators.kdj_d, indicators.kdj_j,
            "看多" if technical_score >= 3 else ("看空" if technical_score <= 1 else "中性")
        ),
        investment="基于当前技术指标，综合评分 {}/5。建议配置 AI API Key 获取更深入的投资分析。".format(technical_score),
        regulatory="需要 AI API Key 进行监管风险评估。建议在设置中配置 Google AI API Key。",
        ecosystem="当前资金流向趋势: {}。需要 AI API Key 进行生态周期分析。".format(
            money_flow.trend if money_flow else "无数据"
        )
    )
    
    # Determine rating
    if technical_score >= 4:
        rating = "Strong Buy (基于技术指标)"
    elif technical_score >= 3:
        rating = "Buy (基于技术指标)"
    elif technical_score >= 2:
        rating = "Hold (基于技术指标)"
    else:
        rating = "Sell (基于技术指标)"
    
    verdict = FinalVerdict(
        pre_mortem="⚠️ 未配置 AI API Key，当前仅提供基于规则的技术分析。",
        cycle="需要 AI 分析确定周期位置",
        rating=rating,
        why="基于 {} 个技术指标看多，{} 个看空。MACD {}, RSI {}".format(
            technical_score, 5 - technical_score,
            "金叉" if indicators.macd > indicators.macd_signal else "死叉",
            rsi_status
        ),
        target_price=round(quote.price * 1.1, 2) if technical_score >= 3 else None,
        stop_loss=round(quote.price * 0.92, 2)
    )
    
    return pillars, verdict

@router.post("/{code}/analyze", response_model=StockAnalysisResult)
async def analyze_stock(code: str = Path(..., description="Stock code")):
    """Perform full 5-pillar analysis on a stock"""
    # Get quote
    quote = await data_service.get_stock_quote(code)
    if not quote:
        raise HTTPException(status_code=404, detail=f"Stock {code} not found")
    
    # Get historical data and calculate indicators
    history = await data_service.get_stock_history(code)
    if history is None or history.empty:
        raise HTTPException(status_code=404, detail=f"No historical data for {code}")
    
    indicators = indicator_service.calculate_all(history)
    if not indicators:
        raise HTTPException(status_code=500, detail="Failed to calculate indicators")
    
    # Get money flow
    money_flow = await data_service.get_stock_money_flow(code)
    
    # Get financials (optional)
    financials = await data_service.get_stock_financials(code)
    
    # Get multi-timeframe data for deeper analysis
    multi_tf_data = await data_service.get_multi_timeframe_history(code)
    multi_tf_analysis = indicator_service.analyze_multi_timeframe(multi_tf_data) if multi_tf_data else None
    
    # Get industry comparison
    industry_comparison = await data_service.get_industry_comparison(code)
    
    # Try AI analysis first, fall back to rule-based if no API key
    try:
        pillars, verdict = await ai_service.analyze_stock(
            quote=quote,
            indicators=indicators,
            money_flow=money_flow,
            financials=financials,
            multi_tf_analysis=multi_tf_analysis,
            industry_comparison=industry_comparison
        )
    except ValueError as e:
        # No API key configured, use rule-based analysis
        print(f"AI analysis not available: {e}, using rule-based analysis")
        pillars, verdict = generate_rule_based_analysis(quote, indicators, money_flow)
    except Exception as e:
        # Other AI errors, also fall back to rule-based
        print(f"AI analysis failed: {e}, using rule-based analysis")
        pillars, verdict = generate_rule_based_analysis(quote, indicators, money_flow)
    
    result = StockAnalysisResult(
        quote=quote,
        indicators=indicators,
        money_flow=money_flow or StockMoneyFlow(
            main_net_inflow_today=0,
            main_net_inflow_5d=0,
            main_net_inflow_10d=0,
            retail_net_inflow_today=0,
            large_order_ratio=0,
            trend="数据暂不可用"
        ),
        pillars=pillars,
        verdict=verdict,
        analyzed_at=datetime.now()
    )
    
    # 保存到历史记录 - 保存完整的分析结果以便后续查看
    try:
        # 构建完整的分析结果用于保存
        full_result = {
            "quote": quote.model_dump() if hasattr(quote, 'model_dump') else quote.dict(),
            "indicators": indicators.model_dump() if hasattr(indicators, 'model_dump') else indicators.dict(),
            "money_flow": (money_flow.model_dump() if hasattr(money_flow, 'model_dump') else money_flow.dict()) if money_flow else {
                "main_net_inflow_today": 0,
                "main_net_inflow_5d": 0,
                "main_net_inflow_10d": 0,
                "retail_net_inflow_today": 0,
                "large_order_ratio": 0,
                "trend": "数据暂不可用"
            },
            "pillars": pillars.model_dump() if hasattr(pillars, 'model_dump') else pillars.dict(),
            "verdict": verdict.model_dump() if hasattr(verdict, 'model_dump') else verdict.dict()
        }
        await save_analysis_history(
            stock_code=quote.code,
            stock_name=quote.name,
            market=quote.market.value,
            rating=verdict.rating,
            analysis_result=json.dumps(full_result, ensure_ascii=False, default=str)
        )
    except Exception as e:
        print(f"Error saving history: {e}")
    
    return result

@router.get("/{code}/signals")
async def get_stock_signals(code: str = Path(..., description="Stock code")):
    """Get technical signal summary for a stock"""
    # Get quote
    quote = await data_service.get_stock_quote(code)
    if not quote:
        raise HTTPException(status_code=404, detail=f"Stock {code} not found")
    
    # Get historical data and calculate indicators
    history = await data_service.get_stock_history(code)
    if history is None or history.empty:
        raise HTTPException(status_code=404, detail=f"No historical data for {code}")
    
    indicators = indicator_service.calculate_all(history)
    if not indicators:
        raise HTTPException(status_code=500, detail="Failed to calculate indicators")
    
    # Get signal summary
    signals = indicator_service.get_signal_summary(indicators, quote.price)
    
    return {
        "code": code,
        "name": quote.name,
        "price": quote.price,
        "indicators": indicators,
        "signals": signals
    }


# 历史记录 API
@router.get("/history/list")
async def list_history(limit: int = 20):
    """Get analysis history list"""
    history = await get_analysis_history(limit)
    return {"history": history}

@router.get("/history/{history_id}")
async def get_history_by_id(history_id: int):
    """Get a specific history record with full details"""
    import json
    detail = await get_history_detail(history_id)
    if not detail:
        raise HTTPException(status_code=404, detail="历史记录不存在")
    
    # Parse the analysis_result JSON
    try:
        if detail.get("analysis_result"):
            detail["analysis_data"] = json.loads(detail["analysis_result"])
    except:
        detail["analysis_data"] = None
    
    return detail

@router.delete("/history/{history_id}")
async def remove_history(history_id: int):
    """Delete a specific history record"""
    await delete_analysis_history(history_id)
    return {"message": "删除成功"}

@router.delete("/history/clear/all")
async def clear_history():
    """Clear all history records"""
    await clear_all_history()
    return {"message": "已清空所有历史记录"}


@router.get("/{code}/deep-analysis")
async def deep_analysis_stock(code: str = Path(..., description="Stock code")):
    """
    执行深度投资分析
    
    基于 SKILL.md 五大支柱框架 + 价值投资估值模块：
    1. 🏛️ 财务深度分析（自由现金流、盈利质量、负债结构）
    2. 🌍 市场深度分析（趋势、情绪、宏观、催化剂）
    3. ♟️ 投资深度分析（护城河、风险回报、内部人动向）
    4. ⚖️ 监管与治理分析（监管风险、税务、治理）
    5. 🕸️ 生态与周期分析（价值链、周期阶段、预期差）
    
    额外模块：
    - 内在价值计算（DCF、Graham、历史 PE/PB）
    - 质量因子评分（盈利、稳定、成长、健康、分红）
    - 技术形态分析（形态识别、支撑阻力、量能）
    """
    start_time = datetime.now()
    
    # Step 1: 获取基础数据
    quote = await data_service.get_stock_quote(code)
    if not quote:
        raise HTTPException(status_code=404, detail=f"股票 {code} 不存在")
    
    # 获取历史数据
    history = await data_service.get_stock_history(code, days=120)
    if history is None or history.empty:
        raise HTTPException(status_code=404, detail=f"无法获取 {code} 的历史数据")
    
    # 计算技术指标
    indicators = indicator_service.calculate_all(history)
    if not indicators:
        raise HTTPException(status_code=500, detail="技术指标计算失败")
    
    # 获取资金流向（可选）
    money_flow = await data_service.get_stock_money_flow(code)
    
    # 获取财务数据
    financials = await data_service.get_stock_financials(code)
    if not financials:
        financials = {}
    
    # Step 2: 价值投资估值计算
    eps = financials.get('eps_ttm', 0) or 0
    fcf = financials.get('free_cashflow', 0) or 0
    market_cap = financials.get('market_cap', 1) or 1
    shares = market_cap / quote.price if quote.price > 0 else 1
    growth_rate = financials.get('earnings_growth', 10) or 10
    book_value = financials.get('book_value', 0) or 0
    
    intrinsic_value = value_calculator.calculate_intrinsic_value(
        current_price=quote.price,
        eps=eps,
        free_cash_flow=fcf,
        shares_outstanding=shares,
        growth_rate=growth_rate,
        book_value=book_value
    )
    
    # Step 3: 质量因子评分
    quality_score = quality_analyzer.calculate_quality_score(financials)
    
    # Step 4: 技术形态分析
    technical_pattern = technical_pattern_analyzer.analyze(history)
    
    # Step 4.5: 行业对比数据
    industry_comparison = None
    try:
        industry_comparison = await data_service.get_industry_comparison(code)
    except Exception as e:
        print(f"Industry comparison error (non-fatal): {e}")
    
    # Step 5: 新闻搜索（如果配置了 Tavily API）
    news_result = None
    news_sentiment = None
    try:
        news_search_result = await news_service.search_stock_news(
            stock_code=quote.code,
            stock_name=quote.name,
            max_results=5
        )
        if news_search_result.news:
            news_sentiment = await news_service.analyze_news_sentiment(news_search_result.news)
            news_result = {
                "news": news_search_result.news,
                "sentiment_summary": news_sentiment.get("summary", ""),
                **news_sentiment
            }
    except Exception as e:
        print(f"News search error (non-fatal): {e}")
    
    # Step 6: 机构持仓数据
    institutional_holdings = None
    try:
        institutional_holdings = await data_service.get_institutional_holdings(code)
    except Exception as e:
        print(f"Institutional holdings error (non-fatal): {e}")
    
    # Step 6.5: Beta 和相关性分析
    beta_correlation = None
    try:
        beta_correlation = await data_service.get_beta_correlation(code)
    except Exception as e:
        print(f"Beta correlation error (non-fatal): {e}")
    
    # Step 6.6: 市场情绪温度计
    market_sentiment = None
    try:
        market_sentiment = await data_service.get_market_sentiment()
    except Exception as e:
        print(f"Market sentiment error (non-fatal): {e}")
    
    # Step 6.7: 催化剂日历
    catalyst_calendar = None
    try:
        catalyst_calendar = await data_service.get_catalyst_calendar(code)
    except Exception as e:
        print(f"Catalyst calendar error (non-fatal): {e}")
    
    # Step 7: AI 深度分析
    ai_result = await deep_analysis_ai_service.perform_deep_analysis(
        quote=quote,
        indicators=indicators,
        money_flow=money_flow,
        financials=financials,
        history_df=history,
        intrinsic_value=intrinsic_value,
        quality_score=quality_score,
        technical_pattern=technical_pattern,
        news_result=news_result
    )
    
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    if not ai_result.get('success'):
        raise HTTPException(
            status_code=500, 
            detail=f"AI 分析失败: {ai_result.get('error', 'Unknown error')}"
        )
    
    ai_data = ai_result['data']
    
    # 构建完整响应
    result = {
        # 基本信息
        "stock_code": quote.code,
        "stock_name": quote.name,
        "current_price": quote.price,
        "change_percent": quote.change_percent,
        
        # 价值投资估值
        "intrinsic_value": {
            "dcf_value": intrinsic_value.dcf_value,
            "graham_value": intrinsic_value.graham_value,
            "historical_pe_value": intrinsic_value.historical_pe_value,
            "historical_pb_value": intrinsic_value.historical_pb_value,
            "average_intrinsic_value": intrinsic_value.average_intrinsic_value,
            "margin_of_safety": intrinsic_value.margin_of_safety,
            "valuation_status": intrinsic_value.valuation_status
        },
        
        # 质量因子评分
        "quality_score": {
            "profitability": quality_score.profitability_score,
            "stability": quality_score.stability_score,
            "growth": quality_score.growth_score,
            "financial_health": quality_score.financial_health_score,
            "dividend": quality_score.dividend_score,
            "total": quality_score.total_score,
            "grade": quality_score.quality_grade
        },
        
        # 技术形态分析
        "technical_pattern": {
            "pattern_name": technical_pattern.pattern_name,
            "pattern_type": technical_pattern.pattern_type,
            "reliability": technical_pattern.pattern_reliability,
            "resistance_levels": technical_pattern.resistance_levels,
            "support_levels": technical_pattern.support_levels,
            "volume_analysis": technical_pattern.volume_analysis,
            "technical_score": technical_pattern.technical_score,
            "technical_signal": technical_pattern.technical_signal
        },
        
        # 行业对比
        "industry_comparison": industry_comparison,
        
        # 公司概况
        "company_overview": ai_data.get('company_overview', ''),
        
        # 五大支柱深度分析
        "pillars": {
            "accounting": ai_data.get('accounting_analysis', ''),
            "market": ai_data.get('market_analysis', ''),
            "investment": ai_data.get('investment_analysis', ''),
            "regulatory": ai_data.get('regulatory_analysis', ''),
            "ecosystem": ai_data.get('ecosystem_analysis', '')
        },
        
        # 最新消息（如果有）
        "news": {
            "items": [
                {
                    "title": item.title,
                    "summary": item.summary,
                    "source": item.source,
                    "url": item.url,
                    "sentiment": item.sentiment
                } for item in (news_result.get("news", []) if news_result else [])
            ],
            "sentiment_summary": news_result.get("sentiment_summary", "") if news_result else "",
            "overall_sentiment": news_result.get("overall", "neutral") if news_result else "neutral",
            "positive_count": news_result.get("positive_count", 0) if news_result else 0,
            "negative_count": news_result.get("negative_count", 0) if news_result else 0
        } if news_result else None,
        
        # 机构持仓
        "institutional_holdings": institutional_holdings,
        
        # Beta 相关性分析
        "beta_correlation": beta_correlation,
        
        # 市场情绪温度计
        "market_sentiment": market_sentiment,
        
        # 催化剂日历
        "catalyst_calendar": catalyst_calendar,
        
        # 三情景分析
        "scenario_analysis": ai_data.get('scenario_analysis', None),
        
        # 信念强度
        "conviction_level": ai_data.get('conviction_level', None),
        
        # 仓位管理
        "position_sizing": ai_data.get('position_sizing', None),
        
        # 退出策略
        "exit_strategy": ai_data.get('exit_strategy', None),
        
        # 机会成本分析
        "opportunity_cost": ai_data.get('opportunity_cost', None),
        
        # 综合结论
        "verdict": {
            "pre_mortem": ai_data.get('pre_mortem', ''),
            "cycle_position": ai_data.get('cycle_position', ''),
            "final_rating": ai_data.get('final_rating', '持有'),
            "rating_reason": ai_data.get('rating_reason', ''),
            "buy_price": ai_data.get('buy_price'),
            "target_price": ai_data.get('target_price'),
            "stop_loss": ai_data.get('stop_loss'),
            "full_report": ai_data.get('full_report', '')
        },
        
        # 元数据
        "analyzed_at": datetime.now().isoformat(),
        "analysis_duration_seconds": round(duration, 2),
        
        # 免责声明
        "disclaimer": "⚠️ 免责声明：本分析仅供教育目的，不构成专业的财务或法律建议。投资有风险，决策需谨慎。"
    }
    
    # 保存到历史记录（深度分析类型）
    try:
        await save_analysis_history(
            stock_code=quote.code,
            stock_name=quote.name,
            market=quote.market.value,
            rating=ai_data.get('final_rating', '持有'),
            analysis_result=json.dumps(result, ensure_ascii=False, default=str),
            analysis_type="deep"
        )
    except Exception as e:
        print(f"Error saving deep analysis history: {e}")
    
    return result


