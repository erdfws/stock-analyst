"""
Deep Analysis AI Service - 深度分析 AI 服务
基于 SKILL.md 五大支柱框架进行逐步深入分析
"""
import google.generativeai as genai
from typing import Optional, Dict, Any, List
from datetime import datetime
import json
from app.database import get_setting
from app.services.deep_analysis_service import (
    DeepAnalysisResult,
    value_calculator,
    quality_analyzer,
    technical_pattern_analyzer
)


# 深度分析提示词模板 - 五大支柱逐步分析
DEEP_ANALYSIS_PROMPT = """
You are the **Rich Dad Investment Committee**. You are a rigorous, skeptical value investor following the principles of Warren Buffett and Charlie Munger.

**重要：请用简体中文回复所有分析内容，必须引用具体数据支持每个论点。**

Current Date: {current_date}

## 股票信息
- **公司**: {stock_name} ({stock_code})
- **当前价格**: {current_price}
- **涨跌幅**: {change_percent}%

## 财务数据
{financial_data}

## 技术面数据
{technical_data}

## 资金流向
{money_flow_data}

## 主营业务描述
{business_description}

## 价值投资估值模块结果
{valuation_data}

## 质量因子评分结果
{quality_data}

## 技术形态分析结果
{technical_pattern_data}

## 📰 最新市场消息
{news_data}

---

## 分析任务

请按照价值投资框架，逐一深入分析以下五大支柱。每个支柱必须：
1. **引用具体数据**（财务数字、估值指标等）
2. **给出明确结论**（看好/看淡/中性）
3. **指出关键风险点**

### 1. 🏛️ 财务分析 (Accounting) - 财务识字能力

深入分析公司的财务健康状况，重点关注：
- **自由现金流**: FCF 是否为正且增长？现金流是真实的利润来源
- **盈利质量**: GAAP 与 Non-GAAP 盈利差异，识别隐藏的费用
- **负债结构**: 债务权益比是否安全？债务是否可控？
- **资本效率**: ROE 和 ROIC 是否优于同行？管理层是否善用资本？
- **估值合理性**: PE/PB/PEG 是否合理？与内在价值相比如何？

### 2. 🌍 市场分析 (Market) - 供需科学

分析市场技术面和情绪：
- **趋势判断**: 股价是否处于长期上升趋势（高于 MA60）？
- **市场情绪**: RSI 是否超买（>70）或超卖（<30）？当前是贪婪还是恐惧？
- **宏观环境**: 利率政策对该公司有何影响？
- **催化剂**: 近期有何事件可能改变供需曲线？

### 3. ♟️ 投资分析 (Investment) - 价值投资核心

从价值投资角度分析：
- **护城河评估**: 公司是否有持久竞争优势？核心技术是否有被颠覆的风险？
- **风险回报比**: 安全边际是多少？上涨空间与下跌风险比较
- **内部人动向**: 管理层是在买入还是卖出？这透露什么信号？
- **投资定位**: 这是现金流型资产（分红）还是资本增值型资产（成长）？

### 4. ⚖️ 监管与治理 (Regulatory)

扫描外部威胁和内部问题：
- **监管风险**: 是否面临反垄断、出口管制或行业监管压力？
- **税务效率**: 分红的税务影响如何？
- **公司治理**: 股权结构是否合理？是否存在管理层问题？

### 5. 🕸️ 生态与周期 (Ecosystem)

针对科技/周期性行业的额外分析：
- **价值链定位**: 公司在产业链中的位置？客户集中度风险？
- **周期阶段**: 当前处于资本开支周期的哪个阶段？
- **预期差**: 市场预期与现实之间有何差距？

---

## 输出格式

请以 JSON 格式输出，必须包含以下字段：

{{
    "company_overview": "🏢 公司概况（300-500字，必须包含：1. 公司主营业务是什么；2. 核心产品/服务及市场地位；3. 近期业务进展和发展战略；4. 主要竞争对手和竞争格局；5. 所处行业的发展阶段和趋势）",
    
    "accounting_analysis": "🏛️ 财务分析（500-800字，必须引用具体财务数据，分析自由现金流、盈利质量、负债、ROE等）",
    
    "market_analysis": "🌍 市场分析（400-600字，分析技术趋势、市场情绪、宏观环境、潜在催化剂）",
    
    "investment_analysis": "♟️ 投资分析（500-800字，重点分析护城河、主营业务竞争优势、技术壁垒、安全边际、内部人动向）",
    
    "regulatory_analysis": "⚖️ 监管与治理分析（300-400字，扫描监管风险和治理问题）",
    
    "ecosystem_analysis": "🕸️ 生态与周期分析（400-500字，分析产业链位置、周期阶段、预期差）",
    
    "pre_mortem": "📉 Pre-Mortem 反向思考：假设一年后股价下跌50%，最可能的原因是什么？（必须基于数据给出2-3个具体风险）",
    
    "scenario_analysis": {{
        "bull_case": {{
            "target_price": 乐观情景目标价（数字，通常为内在价值的1.2-1.5倍）,
            "probability": "25-35%",
            "trigger": "触发乐观情景的条件（如：业绩超预期、行业政策利好、产品爆发等）"
        }},
        "base_case": {{
            "target_price": 基准情景目标价（数字，基于合理估值）,
            "probability": "40-50%",
            "trigger": "基准假设说明（如：业绩稳定增长、行业维持现状等）"
        }},
        "bear_case": {{
            "target_price": 悲观情景目标价（数字，通常为当前价的0.6-0.8倍）,
            "probability": "15-25%",
            "trigger": "触发悲观情景的条件（如：行业下行、竞争加剧、业绩不及预期等）"
        }}
    }},
    
    "cycle_position": "早期/中期/晚期/衰退期",
    
    "final_rating": "强烈买入/买入/持有/卖出/强烈卖出",
    
    "rating_reason": "一句话总结最强论点（必须引用关键数据）",
    
    "buy_price": 建议买入价（数字，基于安全边际计算）,
    
    "target_price": 目标价（数字，基于内在价值或分析师共识）,
    
    "stop_loss": 止损价（数字，通常为买入价的92-95%）,
    
    "conviction_level": {{
        "level": "high/medium/low（信念强度：high=可重仓10-15%，medium=标准仓5-8%，low=轻仓2-3%）",
        "reason": "信念强度的依据（如：财务稳健+估值便宜+护城河明确=high）"
    }},
    
    "position_sizing": {{
        "suggested_weight": "建议仓位百分比（如5%）",
        "max_weight": "最大仓位限制（如8%）",
        "scaling_strategy": "分批建仓策略（如：首批50%，突破阻力位加仓30%，回踩确认加仓20%）"
    }},
    
    "exit_strategy": {{
        "profit_taking": [
            {{"at_return": "盈利20%", "action": "减仓30%锁定利润"}},
            {{"at_return": "达到目标价", "action": "减仓50%"}},
            {{"at_return": "超过目标价20%", "action": "清仓"}}
        ],
        "stop_loss_rules": {{
            "initial_stop": "初始止损位说明",
            "trailing_stop": "移动止损规则（如：股价上涨10%后，止损位上移至成本价）"
        }},
        "time_stop": "时间止损（如：持有6个月无明显突破则重新评估）"
    }},
    
    "opportunity_cost": {{
        "expected_annual_return": "预期年化收益率（基于目标价和当前价计算）",
        "vs_risk_free": "相对无风险利率(2.5%)的超额收益",
        "vs_market_index": "相对沪深300历史平均收益(8%)的超额预期",
        "hurdle_rate_pass": true或false（是否达到15%的门槛收益率）,
        "verdict": "✅机会成本合理 / ⚠️机会成本偏高"
    }},
    
    "full_report": "完整研报摘要（200-300字，综合所有分析的核心结论，适合分享给他人）"
}}

Respond ONLY with valid JSON. No markdown, no explanation before or after.
"""


class DeepAnalysisAIService:
    """深度分析 AI 服务"""
    
    def __init__(self):
        self._model = None
        self._api_key = None
        self._model_name = None
    
    async def _get_model(self):
        """获取 Gemini 模型实例"""
        import os
        
        # 设置代理
        proxy = await get_setting("proxy_url", "")
        if proxy:
            os.environ['HTTP_PROXY'] = proxy
            os.environ['HTTPS_PROXY'] = proxy
        
        api_key = await get_setting("google_api_key")
        model_name = await get_setting("selected_model", "gemini-2.0-flash")
        
        if not api_key:
            raise ValueError("Google API Key not configured")
        
        if api_key != self._api_key or model_name != self._model_name:
            genai.configure(api_key=api_key)
            self._model = genai.GenerativeModel(model_name)
            self._api_key = api_key
            self._model_name = model_name
        
        return self._model
    
    def _format_valuation_data(self, intrinsic_value) -> str:
        """格式化估值数据"""
        return f"""
- **DCF 现金流折现估值**: {intrinsic_value.dcf_value or 'N/A'}
- **Graham 格雷厄姆估值**: {intrinsic_value.graham_value or 'N/A'}
- **历史 PE 中位数估值**: {intrinsic_value.historical_pe_value or 'N/A'}
- **历史 PB 中位数估值**: {intrinsic_value.historical_pb_value or 'N/A'}
- **平均内在价值**: {intrinsic_value.average_intrinsic_value or 'N/A'}
- **当前价格**: {intrinsic_value.current_price}
- **安全边际**: {intrinsic_value.margin_of_safety}%
- **估值状态**: {intrinsic_value.valuation_status}
"""
    
    def _format_quality_data(self, quality_score) -> str:
        """格式化质量评分"""
        return f"""
- **盈利能力**: {quality_score.profitability_score}/100
- **稳定性**: {quality_score.stability_score}/100
- **成长性**: {quality_score.growth_score}/100
- **财务健康**: {quality_score.financial_health_score}/100
- **分红能力**: {quality_score.dividend_score}/100
- **综合评分**: {quality_score.total_score}/100
- **质量评级**: {quality_score.quality_grade}
"""
    
    def _format_technical_pattern(self, tech_pattern) -> str:
        """格式化技术形态"""
        return f"""
- **形态名称**: {tech_pattern.pattern_name}
- **形态类型**: {tech_pattern.pattern_type}
- **可信度**: {tech_pattern.pattern_reliability}%
- **阻力位**: {', '.join(map(str, tech_pattern.resistance_levels)) or 'N/A'}
- **支撑位**: {', '.join(map(str, tech_pattern.support_levels)) or 'N/A'}
- **ATR(14)**: {tech_pattern.atr_14 or 'N/A'}
- **量能分析**: {tech_pattern.volume_analysis}
- **技术评分**: {tech_pattern.technical_score}/100
- **技术信号**: {tech_pattern.technical_signal}
"""
    
    def _format_news_data(self, news_result) -> str:
        """格式化新闻数据"""
        if not news_result or not news_result.news:
            return "暂无最新消息（未配置新闻搜索 API）"
        
        lines = [f"**消息面整体判断**: {news_result.get('sentiment_summary', '中性')}"]
        for i, item in enumerate(news_result.news[:5], 1):
            sentiment_icon = "🟢" if item.sentiment == "positive" else "🔴" if item.sentiment == "negative" else "⚪"
            lines.append(f"{i}. {sentiment_icon} **{item.title}**")
            lines.append(f"   - 摘要: {item.summary[:100]}...")
            lines.append(f"   - 来源: {item.source}")
        
        return "\n".join(lines)
    
    async def perform_deep_analysis(
        self,
        quote,
        indicators,
        money_flow,
        financials: Dict[str, Any],
        history_df,
        intrinsic_value,
        quality_score,
        technical_pattern,
        news_result=None  # 新增新闻结果参数
    ) -> Dict[str, Any]:
        """执行深度分析"""
        
        start_time = datetime.now()
        model = await self._get_model()
        
        # 格式化财务数据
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
- 营收同比: {fmt_pct(financials.get('revenue_growth'))}
- 利润同比: {fmt_pct(financials.get('earnings_growth'))}

### 财务健康
- 总市值: {fmt_num(financials.get('market_cap'))}
- 总营收: {fmt_num(financials.get('total_revenue'))}
- 自由现金流: {fmt_num(financials.get('free_cashflow'))}
- 负债权益比: {fmt_num(financials.get('debt_to_equity'))} | 流动比率: {fmt_num(financials.get('current_ratio'))}

### 分红
- 股息率: {fmt_pct(financials.get('dividend_yield'))} | 派息比率: {fmt_pct(financials.get('payout_ratio'))}

### 分析师观点
- 分析师评级: {financials.get('recommendation', 'N/A')}
- 分析师目标价: {fmt_num(financials.get('target_mean_price'))}

### 风险指标
- Beta: {fmt_num(financials.get('beta'))}
- 52周最高: {fmt_num(financials.get('fifty_two_week_high'))} | 52周最低: {fmt_num(financials.get('fifty_two_week_low'))}
"""
        
        # 格式化技术数据
        technical_data = f"""
- 均线: MA5={indicators.ma5} | MA10={indicators.ma10} | MA20={indicators.ma20}
- MACD: DIF={indicators.macd:.4f} | DEA={indicators.macd_signal:.4f}
- RSI(14): {indicators.rsi:.1f}
- KDJ: K={indicators.kdj_k:.1f} D={indicators.kdj_d:.1f} J={indicators.kdj_j:.1f}
- 乖离率(MA5): {indicators.bias_ma5 if indicators.bias_ma5 else 'N/A'}%
- 均线排列: {indicators.ma_alignment or 'N/A'}
- 量比: {indicators.volume_ratio or 'N/A'}
- 趋势强度: {indicators.trend_strength or 'N/A'}/100
- 买入信号: {indicators.buy_signal or 'N/A'}
"""
        
        # 资金流向
        if money_flow:
            money_flow_data = f"""
- 今日主力净流入: {money_flow.main_net_inflow_today:,.0f} 元
- 5日主力净流入: {money_flow.main_net_inflow_5d:,.0f} 元
- 资金趋势: {money_flow.trend}
"""
        else:
            money_flow_data = "暂无资金流向数据"
        
        # 格式化新闻数据
        news_data = self._format_news_data(news_result) if news_result else "暂无最新消息（未配置新闻搜索 API）"
        
        # 构建提示词
        prompt = DEEP_ANALYSIS_PROMPT.format(
            current_date=datetime.now().strftime("%Y-%m-%d"),
            stock_name=quote.name,
            stock_code=quote.code,
            current_price=quote.price,
            change_percent=quote.change_percent,
            financial_data=financial_data,
            technical_data=technical_data,
            money_flow_data=money_flow_data,
            business_description=financials.get('description', '暂无业务描述'),
            valuation_data=self._format_valuation_data(intrinsic_value),
            quality_data=self._format_quality_data(quality_score),
            technical_pattern_data=self._format_technical_pattern(technical_pattern),
            news_data=news_data
        )
        
        try:
            response = await model.generate_content_async(prompt)
            result = response.text.strip()
            
            # 解析 JSON
            if result.startswith('```'):
                result = result.split('```')[1]
                if result.startswith('json'):
                    result = result[4:]
            
            data = json.loads(result)
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            return {
                'success': True,
                'data': data,
                'duration': duration
            }
            
        except Exception as e:
            print(f"Deep analysis error: {e}")
            return {
                'success': False,
                'error': str(e),
                'duration': 0
            }


# 单例实例
deep_analysis_ai_service = DeepAnalysisAIService()
