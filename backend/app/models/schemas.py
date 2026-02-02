"""
Pydantic schemas for API requests and responses
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class MarketType(str, Enum):
    A_SHARE = "A"
    HK = "HK"
    US = "US"

# Market Overview
class IndexData(BaseModel):
    name: str
    code: str
    price: float
    change: float
    change_percent: float

class MoneyFlowData(BaseModel):
    north_bound: Optional[float] = None  # 北向资金
    main_net_inflow: float  # 主力净流入
    retail_net_inflow: float  # 散户净流入

class MarketOverview(BaseModel):
    indices: List[IndexData]
    money_flow: MoneyFlowData
    hot_sectors: List[str]
    update_time: datetime

class MarketAnalysis(BaseModel):
    summary: str
    key_points: List[str]
    outlook: str
    generated_at: datetime

# Stock Analysis
class TechnicalIndicators(BaseModel):
    # 均线系统
    ma5: float
    ma10: float
    ma20: float
    ma60: Optional[float] = None
    
    # MACD
    macd: float
    macd_signal: float
    macd_hist: float
    
    # RSI & KDJ
    rsi: float
    kdj_k: float
    kdj_d: float
    kdj_j: float
    
    # ===== 新增：交易理念指标 =====
    # 乖离率 (Bias) - 核心风控指标，>5% 严禁追高
    bias_ma5: Optional[float] = None   # (现价-MA5)/MA5 * 100%
    bias_ma10: Optional[float] = None
    bias_ma20: Optional[float] = None
    
    # 均线排列状态
    ma_alignment: Optional[str] = None  # 多头排列/空头排列/缠绕
    
    # 量比 - 异动检测，>2 表示放量
    volume_ratio: Optional[float] = None
    
    # 换手率 - 活跃度判断
    turnover_rate: Optional[float] = None
    
    # 趋势强度评分 (0-100)
    trend_strength: Optional[int] = None
    
    # 买入信号状态
    buy_signal: Optional[str] = None  # 最佳买点/次优买点/观望/严禁追高

class StockMoneyFlow(BaseModel):
    main_net_inflow_today: float
    main_net_inflow_5d: float
    main_net_inflow_10d: float
    retail_net_inflow_today: float
    large_order_ratio: float  # 大单占比
    trend: str  # 主力吸筹/主力出货/震荡

class StockQuote(BaseModel):
    code: str
    name: str
    market: MarketType
    price: float
    change: float
    change_percent: float
    volume: float
    amount: float
    high: float
    low: float
    open: float
    prev_close: float

class PillarAnalysis(BaseModel):
    accounting: str
    market: str
    investment: str
    regulatory: str
    ecosystem: str

class FinalVerdict(BaseModel):
    pre_mortem: str
    cycle: str
    rating: str
    why: str
    target_price: Optional[float] = None
    stop_loss: Optional[float] = None
    
    # ===== 新增：决策仪表盘字段 =====
    # 核心结论 - 一句话说清
    core_conclusion: Optional[str] = None
    
    # 精确买卖点位
    entry_price: Optional[float] = None  # 建议买入价
    
    # 持仓/空仓分类建议
    advice_for_holders: Optional[str] = None  # 持仓者建议
    advice_for_watchers: Optional[str] = None  # 空仓者建议
    
    # 检查清单 (每项用 ✅/⚠️/❌ 标记)
    checklist: Optional[List[str]] = None
    
    # 风险因素
    risk_factors: Optional[List[str]] = None

class StockAnalysisResult(BaseModel):
    quote: StockQuote
    indicators: TechnicalIndicators
    money_flow: StockMoneyFlow
    pillars: PillarAnalysis
    verdict: FinalVerdict
    analyzed_at: datetime

# Settings
class SettingsUpdate(BaseModel):
    google_api_key: Optional[str] = None
    tavily_api_key: Optional[str] = None
    selected_model: Optional[str] = None
    refresh_interval: Optional[int] = None
    proxy_url: Optional[str] = None

class SettingsResponse(BaseModel):
    google_api_key_set: bool
    selected_model: str
    refresh_interval: int
    available_models: List[str]

class APIKeyValidation(BaseModel):
    api_key: str

class APIKeyValidationResult(BaseModel):
    valid: bool
    message: str
    available_models: Optional[List[str]] = None
