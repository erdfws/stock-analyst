"""
AI Service - Gemini/Gemma API integration for stock analysis
Implements the 5-Pillar Investment Framework
"""
import google.generativeai as genai
from typing import Optional, List, Dict, Any
from datetime import datetime
import os
from app.database import get_setting
from app.models.schemas import (
    StockQuote, TechnicalIndicators, StockMoneyFlow,
    PillarAnalysis, FinalVerdict
)

# Stock Skill Prompt Template - Enhanced Version with Decision Dashboard
STOCK_SKILL_PROMPT = """
You are the **Rich Dad Investment Committee**. You act as a rigorous, skeptical analyst.
Your job is to find the *truth* behind the numbers (Map vs. Territory) and protect the user's capital.

**重要：请用简体中文回复所有分析内容，数据分析要具体引用提供的数字。**

Current Date: {current_date}

## 股票基本信息
- **股票**: {stock_name} ({stock_code})
- **市场**: {market}
- **当前价格**: {price} ({change_percent}%)

## 技术面数据
{technical_data}

## 资金流向数据
{money_flow_data}

## 财务数据
{financial_data}

## 交易理念核心指标
{trading_philosophy_data}

## 分析任务
使用5大支柱框架深度分析这只股票。每个支柱必须**引用具体数据**进行分析。

### 1. 🏛️ 财务分析 (Accounting) - 基于以上财务数据
- 盈利能力: ROE、利润率水平如何？与行业平均比较
- 成长性: 营收和利润同比增长情况
- 财务健康: 负债率、现金流情况
- 估值水平: PE/PB/PS 是否合理？

### 2. 🌍 市场分析 (Market) - 基于技术指标和资金流向
- 趋势判断: 均线排列、MACD 状态
- 超买超卖: RSI 和 KDJ 信号
- 资金动向: 主力资金流入/流出趋势
- 分析师观点: 如果有分析师评级和目标价

### 3. ♟️ 投资分析 (Investment)
- 估值定位: 当前价格相对52周高低点位置
- 风险回报比: 基于目标价和止损位计算
- **护城河评估**: 根据主营业务描述，分析公司的**核心产品、技术壁垒、竞争优势**
- 安全边际: 是否有足够的安全边际

### 4. ⚖️ 监管与治理 (Regulatory)
- 行业监管风险
- 公司治理问题（如 Beta 值异常高等）
- 潜在政策影响

### 5. 🕸️ 生态与周期 (Ecosystem)
- **主营业务**: 基于公司描述，概括公司的**核心产品和服务**
- 行业周期位置
- 公司规模与员工数
- 近期业绩趋势（营收/利润变化方向）

## 决策仪表盘输出要求

**核心原则：**
1. **严禁追高** - 如果乖离率>5%，必须标记为"观望"或"卖出"
2. **多头排列优先** - 只给多头排列的股票"推荐"评级
3. **精确点位** - 买入价、止损价、目标价必须精确到小数点后两位
4. **检查清单** - 每项必须用 ✅/⚠️/❌ 标记状态

## 输出格式
用中文提供分析，每个分析必须引用具体数据，使用以下 JSON 格式：
{{
    "accounting": "财务分析（3-4句话，必须引用PE/ROE/利润率等具体数字）",
    "market": "市场分析（3-4句话，引用MA/MACD/RSI等技术指标）",
    "investment": "投资分析（3-4句话，分析风险回报和护城河）",
    "regulatory": "监管分析（2-3句话，引用行业和Beta等）",
    "ecosystem": "生态周期分析（2-3句话，引用营收趋势和行业位置）",
    "pre_mortem": "假设一年后下跌50%，最可能的原因是什么？基于数据给出具体风险",
    "cycle": "早期/中期/晚期/衰退期",
    "rating": "强烈买入/买入/持有/卖出/强烈卖出",
    "why": "一句话总结最强论点（中文，引用关键数据）",
    "target_price": 数字或null,
    "stop_loss": 数字或null,
    "core_conclusion": "📌 一句话核心结论，简洁明了说明该买/该卖/该等",
    "entry_price": 数字或null（建议买入价，通常为回踩MA5或MA10附近）,
    "advice_for_holders": "持仓者建议（如：继续持有/逢高减仓/立即止损）",
    "advice_for_watchers": "空仓者建议（如：等待回调/分批建仓/暂时观望）",
    "checklist": [
        "✅/⚠️/❌ 多头排列: 具体状态",
        "✅/⚠️/❌ 乖离率: 具体数值",
        "✅/⚠️/❌ 量能配合: 具体描述",
        "✅/⚠️/❌ 资金流向: 主力净流入/流出",
        "✅/⚠️/❌ 估值水平: PE/PB相对行业"
    ],
    "risk_factors": ["风险1", "风险2", "风险3"]
}}

Respond ONLY with valid JSON. No markdown, no explanation before or after.
"""

MARKET_ANALYSIS_PROMPT = """
You are a professional market analyst. Analyze the current market conditions.

**重要：请用简体中文回复所有分析内容。**

Current Date: {current_date}

## Market Data
{market_data}

## Task
用中文提供全面的市场分析，包括：
1. 整体市场情绪
2. 值得关注的主要趋势
3. 板块轮动信号
4. 风险因素

用中文输出，使用以下 JSON 格式：
{{
    "summary": "2-3句话的市场概述（中文）",
    "key_points": ["要点1（中文）", "要点2（中文）", "要点3（中文）"],
    "outlook": "短期市场展望，1-2句话（中文）"
}}

Respond ONLY with valid JSON.
"""

# Available models - 使用正确的模型 ID
AVAILABLE_MODELS = [
    "gemini-3-flash-preview",
    "gemini-3-pro-preview",
    "gemini-2.5-flash",
    "gemini-2.5-pro",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-1.5-flash",
    "gemini-1.5-pro",
]


class AIService:
    """Service for AI-powered stock analysis using Gemini/Gemma"""
    
    def __init__(self):
        self._model = None
        self._api_key = None
        self._model_name = None
    
    async def _setup_proxy(self):
        """设置 Gemini API 代理"""
        proxy = await get_setting("proxy_url", "")
        if proxy:
            os.environ['HTTP_PROXY'] = proxy
            os.environ['HTTPS_PROXY'] = proxy
            os.environ['http_proxy'] = proxy
            os.environ['https_proxy'] = proxy
    
    async def _get_model(self):
        """Get or create the Gemini model instance"""
        # 设置代理（如果配置了）
        await self._setup_proxy()
        
        api_key = await get_setting("google_api_key")
        model_name = await get_setting("selected_model", "gemini-2.0-flash")
        
        if not api_key:
            raise ValueError("Google API Key not configured")
        
        # Reinitialize if settings changed
        if api_key != self._api_key or model_name != self._model_name:
            genai.configure(api_key=api_key)
            self._model = genai.GenerativeModel(model_name)
            self._api_key = api_key
            self._model_name = model_name
        
        return self._model
    
    async def validate_api_key(self, api_key: str) -> tuple[bool, str, List[str]]:
        """Validate an API key and return available models"""
        try:
            genai.configure(api_key=api_key)
            # Try to list models to validate key
            models = list(genai.list_models())
            model_names = []
            for m in models:
                try:
                    # supported_generation_methods 可能是字符串列表或对象列表
                    methods = m.supported_generation_methods
                    if isinstance(methods, list) and len(methods) > 0:
                        # 检查是否是字符串列表
                        if isinstance(methods[0], str):
                            if 'generateContent' in methods:
                                model_names.append(m.name.replace('models/', ''))
                        else:
                            # 对象列表
                            if 'generateContent' in [method.name for method in methods]:
                                model_names.append(m.name.replace('models/', ''))
                except:
                    pass
            
            if not model_names:
                # 如果没有检测到模型，返回默认列表
                model_names = AVAILABLE_MODELS
            
            return True, "API Key 验证成功", model_names
        except Exception as e:
            return False, f"API Key 验证失败: {str(e)}", []
    
    def get_available_models(self) -> List[str]:
        """Get list of available models"""
        return AVAILABLE_MODELS
    
    async def analyze_stock(
        self,
        quote: StockQuote,
        indicators: TechnicalIndicators,
        money_flow: Optional[StockMoneyFlow],
        financials: Optional[Dict[str, Any]] = None,
        multi_tf_analysis: Optional[Dict[str, Any]] = None,
        industry_comparison: Optional[Dict[str, Any]] = None
    ) -> tuple[PillarAnalysis, FinalVerdict]:
        """Perform 5-pillar analysis on a stock"""
        
        model = await self._get_model()
        
        # Format technical data
        technical_data = f"""
- 均线: MA5={indicators.ma5} | MA10={indicators.ma10} | MA20={indicators.ma20} | MA60={indicators.ma60 or 'N/A'}
- MACD: DIF={indicators.macd:.4f} | DEA={indicators.macd_signal:.4f} | 柱状={indicators.macd_hist:.4f}
- RSI(14): {indicators.rsi:.1f} {'(超买警告)' if indicators.rsi > 70 else '(超卖机会)' if indicators.rsi < 30 else '(正常区间)'}
- KDJ: K={indicators.kdj_k:.1f} D={indicators.kdj_d:.1f} J={indicators.kdj_j:.1f}
- 趋势判断: 价格{'高于' if quote.price > indicators.ma20 else '低于'}MA20，{'多头' if quote.price > indicators.ma5 > indicators.ma10 > indicators.ma20 else '空头' if quote.price < indicators.ma5 < indicators.ma10 < indicators.ma20 else '震荡'}排列
- MACD信号: {'金叉（看涨）' if indicators.macd > indicators.macd_signal else '死叉（看跌）'}
"""
        
        # Add multi-timeframe analysis
        if multi_tf_analysis:
            mtf_summary = f"""
### 多时间框架分析
- 日线趋势: {multi_tf_analysis.get('daily', {}).get('trend', 'N/A') if multi_tf_analysis.get('daily') else 'N/A'}
- 周线趋势: {multi_tf_analysis.get('weekly', {}).get('trend', 'N/A') if multi_tf_analysis.get('weekly') else 'N/A'}
- 月线趋势: {multi_tf_analysis.get('monthly', {}).get('trend', 'N/A') if multi_tf_analysis.get('monthly') else 'N/A'}
- 周期共振: {multi_tf_analysis.get('alignment', 'N/A')}
- 建议: {multi_tf_analysis.get('recommendation', 'N/A')}
"""
            technical_data += mtf_summary
        
        # Format money flow data
        if money_flow:
            money_flow_data = f"""
- 今日主力净流入: {money_flow.main_net_inflow_today:,.0f} 元
- 5日主力净流入: {money_flow.main_net_inflow_5d:,.0f} 元
- 10日主力净流入: {money_flow.main_net_inflow_10d:,.0f} 元
- 大单占比: {money_flow.large_order_ratio:.1f}%
- 资金趋势: {money_flow.trend}
"""
        else:
            money_flow_data = "该市场暂无资金流向数据"
        
        # Format financial data (comprehensive)
        if financials:
            def fmt_num(n, suffix=''):
                if n is None: return 'N/A'
                if abs(n) >= 1e12: return f'{n/1e12:.2f}万亿{suffix}'
                if abs(n) >= 1e8: return f'{n/1e8:.2f}亿{suffix}'
                if abs(n) >= 1e4: return f'{n/1e4:.2f}万{suffix}'
                return f'{n:.2f}{suffix}'
            
            def fmt_pct(n):
                return f'{n:.1f}%' if n is not None else 'N/A'
            
            financial_data = f"""
### 估值指标
- PE(TTM): {fmt_num(financials.get('pe_ttm'))} | PE(Forward): {fmt_num(financials.get('pe_forward'))}
- PB: {fmt_num(financials.get('pb'))} | PS: {fmt_num(financials.get('ps'))} | PEG: {fmt_num(financials.get('peg'))}

### 盈利能力
- ROE: {fmt_pct(financials.get('roe'))} | ROA: {fmt_pct(financials.get('roa'))}
- 毛利率: {fmt_pct(financials.get('gross_margin'))} | 营业利润率: {fmt_pct(financials.get('operating_margin'))} | 净利率: {fmt_pct(financials.get('profit_margin'))}

### 成长性
- 营收同比: {fmt_pct(financials.get('revenue_growth') or financials.get('revenue_yoy'))}
- 利润同比: {fmt_pct(financials.get('earnings_growth') or financials.get('net_income_yoy'))}

### 财务健康
- 总市值: {fmt_num(financials.get('market_cap'))}
- 总营收: {fmt_num(financials.get('total_revenue'))}
- 总负债: {fmt_num(financials.get('total_debt'))} | 现金: {fmt_num(financials.get('total_cash'))}
- 负债权益比: {fmt_num(financials.get('debt_to_equity'))} | 流动比率: {fmt_num(financials.get('current_ratio'))}
- 经营现金流: {fmt_num(financials.get('operating_cashflow'))} | 自由现金流: {fmt_num(financials.get('free_cashflow'))}

### 每股数据
- EPS(TTM): {fmt_num(financials.get('eps_ttm'))} | EPS(Forward): {fmt_num(financials.get('eps_forward'))}
- 每股净资产: {fmt_num(financials.get('book_value'))}

### 分红
- 股息率: {fmt_pct(financials.get('dividend_yield'))} | 派息比率: {fmt_pct(financials.get('payout_ratio'))}

### 分析师观点
- 分析师评级: {financials.get('recommendation', 'N/A')}
- 分析师目标价: {fmt_num(financials.get('target_mean_price'))}
- 覆盖分析师数: {financials.get('number_of_analysts', 'N/A')}

### 风险与波动
- Beta: {fmt_num(financials.get('beta'))}
- 52周最高: {fmt_num(financials.get('fifty_two_week_high'))} | 52周最低: {fmt_num(financials.get('fifty_two_week_low'))}
- 当前价位于52周: {((quote.price - (financials.get('fifty_two_week_low') or quote.price)) / ((financials.get('fifty_two_week_high') or quote.price) - (financials.get('fifty_two_week_low') or quote.price)) * 100):.0f}% if financials.get('fifty_two_week_high') else 'N/A'

### 公司信息
- 行业: {financials.get('sector', 'N/A')} / {financials.get('industry', 'N/A')}
- 员工数: {financials.get('employees', 'N/A')}
- 地区: {financials.get('country', 'N/A')} - {financials.get('city', 'N/A')}

### 主营业务描述
{financials.get('description') or '暂无业务描述'}
"""
        else:
            financial_data = "财务数据暂不可用"
        
        # Add industry comparison
        if industry_comparison:
            industry_data = f"""
### 行业对比分析
- 所属板块: {industry_comparison.get('sector', 'N/A')} / {industry_comparison.get('industry', 'N/A')}
- 行业平均PE: {industry_comparison.get('sector_avg', {}).get('pe', 'N/A')}
- 行业平均PB: {industry_comparison.get('sector_avg', {}).get('pb', 'N/A')}
- 行业平均ROE: {industry_comparison.get('sector_avg', {}).get('roe', 'N/A')}%
- PE估值水平: {industry_comparison.get('valuation_level', {}).get('pe_level', 'N/A')}
- PB估值水平: {industry_comparison.get('valuation_level', {}).get('pb_level', 'N/A')}
- ROE水平: {industry_comparison.get('valuation_level', {}).get('roe_level', 'N/A')}
- 综合估值评估: {industry_comparison.get('valuation_summary', 'N/A')}
"""
            financial_data += industry_data
        
        # 构建交易理念指标数据
        trading_philosophy_data = f"""
- **乖离率(MA5)**: {indicators.bias_ma5 if indicators.bias_ma5 is not None else 'N/A'}% {'🚫严禁追高' if indicators.bias_ma5 and indicators.bias_ma5 > 5 else '⚠️注意风险' if indicators.bias_ma5 and indicators.bias_ma5 > 3 else '✅安全区间' if indicators.bias_ma5 is not None else ''}
- **均线排列**: {indicators.ma_alignment or 'N/A'}
- **量比**: {indicators.volume_ratio or 'N/A'} {'(放量)' if indicators.volume_ratio and indicators.volume_ratio > 2 else '(缩量)' if indicators.volume_ratio and indicators.volume_ratio < 0.5 else ''}
- **趋势强度**: {indicators.trend_strength or 'N/A'}/100
- **系统买入信号**: {indicators.buy_signal or 'N/A'}
"""
        
        prompt = STOCK_SKILL_PROMPT.format(
            current_date=datetime.now().strftime("%Y-%m-%d"),
            stock_name=quote.name,
            stock_code=quote.code,
            market=quote.market.value,
            price=quote.price,
            change_percent=quote.change_percent,
            technical_data=technical_data,
            money_flow_data=money_flow_data,
            financial_data=financial_data,
            trading_philosophy_data=trading_philosophy_data
        )
        
        try:
            response = await model.generate_content_async(prompt)
            result = response.text.strip()
            
            # Parse JSON response
            import json
            # Clean up response if needed
            if result.startswith('```'):
                result = result.split('```')[1]
                if result.startswith('json'):
                    result = result[4:]
            
            data = json.loads(result)
            
            pillars = PillarAnalysis(
                accounting=data.get('accounting', 'Analysis not available'),
                market=data.get('market', 'Analysis not available'),
                investment=data.get('investment', 'Analysis not available'),
                regulatory=data.get('regulatory', 'Analysis not available'),
                ecosystem=data.get('ecosystem', 'Analysis not available')
            )
            
            verdict = FinalVerdict(
                pre_mortem=data.get('pre_mortem', 'Unknown'),
                cycle=data.get('cycle', 'Unknown'),
                rating=data.get('rating', 'Hold'),
                why=data.get('why', 'Insufficient data'),
                target_price=data.get('target_price'),
                stop_loss=data.get('stop_loss'),
                # 新增：决策仪表盘字段
                core_conclusion=data.get('core_conclusion'),
                entry_price=data.get('entry_price'),
                advice_for_holders=data.get('advice_for_holders'),
                advice_for_watchers=data.get('advice_for_watchers'),
                checklist=data.get('checklist', []),
                risk_factors=data.get('risk_factors', [])
            )
            
            return pillars, verdict
            
        except Exception as e:
            print(f"Error in AI analysis: {e}")
            # Return default analysis on error
            pillars = PillarAnalysis(
                accounting="⚠️ AI 分析暂时不可用",
                market="⚠️ AI 分析暂时不可用",
                investment="⚠️ AI 分析暂时不可用",
                regulatory="⚠️ AI 分析暂时不可用",
                ecosystem="⚠️ AI 分析暂时不可用"
            )
            verdict = FinalVerdict(
                pre_mortem="AI 分析失败",
                cycle="Unknown",
                rating="Hold",
                why=f"AI 分析出错: {str(e)}"
            )
            return pillars, verdict
    
    async def analyze_market(self, indices: List[Dict], money_flow: Dict, hot_sectors: List[str]) -> Dict:
        """Generate AI market analysis"""
        
        model = await self._get_model()
        
        market_data = f"""
## Major Indices
{chr(10).join([f"- {idx['name']}: {idx['price']} ({idx['change_percent']:+.2f}%)" for idx in indices])}

## Money Flow
- North-bound Capital: {money_flow.get('north_bound', 'N/A')}
- Main Net Inflow: {money_flow.get('main_net_inflow', 0):,.0f}
- Retail Net Inflow: {money_flow.get('retail_net_inflow', 0):,.0f}

## Hot Sectors
{', '.join(hot_sectors) if hot_sectors else 'No data available'}
"""
        
        prompt = MARKET_ANALYSIS_PROMPT.format(
            current_date=datetime.now().strftime("%Y-%m-%d"),
            market_data=market_data
        )
        
        try:
            response = await model.generate_content_async(prompt)
            result = response.text.strip()
            
            import json
            if result.startswith('```'):
                result = result.split('```')[1]
                if result.startswith('json'):
                    result = result[4:]
            
            return json.loads(result)
            
        except Exception as e:
            print(f"Error in market analysis: {e}")
            return {
                "summary": "AI 市场分析暂时不可用",
                "key_points": ["请检查 API Key 配置"],
                "outlook": "无法生成市场展望"
            }


# Singleton instance
ai_service = AIService()
