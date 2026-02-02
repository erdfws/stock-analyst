"""
Deep Analysis Service - 深度投资分析服务
基于 SKILL.md 五大支柱框架 + 价值投资估值模块
"""
from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel
import math


class IntrinsicValueResult(BaseModel):
    """内在价值计算结果"""
    dcf_value: Optional[float] = None           # DCF 现金流折现值
    graham_value: Optional[float] = None        # Graham 公式估值
    historical_pe_value: Optional[float] = None # 历史 PE 估值
    historical_pb_value: Optional[float] = None # 历史 PB 估值
    average_intrinsic_value: Optional[float] = None  # 平均内在价值
    current_price: float
    margin_of_safety: Optional[float] = None    # 安全边际百分比
    valuation_status: str  # 低估/合理/高估


class QualityScore(BaseModel):
    """质量因子评分"""
    profitability_score: int       # 盈利能力 0-100
    stability_score: int           # 稳定性 0-100
    growth_score: int              # 成长性 0-100
    financial_health_score: int    # 财务健康 0-100
    dividend_score: int            # 分红能力 0-100
    total_score: int               # 综合评分 0-100
    quality_grade: str             # A/B/C/D/F


class TechnicalPatternResult(BaseModel):
    """技术形态分析结果"""
    pattern_name: str              # 形态名称
    pattern_type: str              # 看涨/看跌/中性
    pattern_reliability: int       # 可信度 0-100
    pattern_target: Optional[float] = None  # 目标位
    resistance_levels: List[float] # 阻力位
    support_levels: List[float]    # 支撑位
    atr_14: Optional[float] = None # 14日ATR
    volume_analysis: str           # 量能分析
    technical_score: int           # 技术评分 0-100
    technical_signal: str          # 买入/卖出/观望


class DeepAnalysisResult(BaseModel):
    """深度分析完整结果"""
    # 基本信息
    stock_code: str
    stock_name: str
    current_price: float
    
    # 五大支柱深度分析
    accounting_analysis: str       # 🏛️ 财务深度分析
    market_analysis: str           # 🌍 市场深度分析
    investment_analysis: str       # ♟️ 投资深度分析
    regulatory_analysis: str       # ⚖️ 监管与治理分析
    ecosystem_analysis: str        # 🕸️ 生态与周期分析
    
    # 价值投资模块
    intrinsic_value: IntrinsicValueResult
    quality_score: QualityScore
    
    # 技术形态分析
    technical_pattern: TechnicalPatternResult
    
    # 综合结论
    pre_mortem: str                # Pre-Mortem 反向思考
    cycle_position: str            # 周期位置
    final_rating: str              # 最终评级
    rating_reason: str             # 评级理由
    buy_price: Optional[float]     # 建议买入价
    target_price: Optional[float]  # 目标价
    stop_loss: Optional[float]     # 止损价
    
    # 完整研报
    full_report: str
    
    # 元数据
    analyzed_at: datetime
    analysis_duration_seconds: float


class ValueInvestingCalculator:
    """价值投资计算器"""
    
    def calculate_dcf_value(
        self,
        free_cash_flow: float,
        growth_rate: float,         # 预期增长率
        discount_rate: float = 0.10, # 折现率（通常 10%）
        terminal_growth: float = 0.03, # 永续增长率（通常 3%）
        years: int = 10,
        shares_outstanding: float = 1
    ) -> Optional[float]:
        """
        DCF 现金流折现模型
        
        内在价值 = Σ(FCF × (1+g)^n / (1+r)^n) + 终值/(1+r)^n
        """
        if free_cash_flow <= 0 or shares_outstanding <= 0:
            return None
        
        try:
            total_pv = 0
            
            # 计算前 n 年的现金流现值
            for year in range(1, years + 1):
                future_fcf = free_cash_flow * ((1 + growth_rate) ** year)
                pv = future_fcf / ((1 + discount_rate) ** year)
                total_pv += pv
            
            # 计算终值（Gordon Growth Model）
            terminal_fcf = free_cash_flow * ((1 + growth_rate) ** years) * (1 + terminal_growth)
            terminal_value = terminal_fcf / (discount_rate - terminal_growth)
            terminal_pv = terminal_value / ((1 + discount_rate) ** years)
            
            total_pv += terminal_pv
            
            # 每股内在价值
            intrinsic_per_share = total_pv / shares_outstanding
            
            return round(intrinsic_per_share, 2)
        except Exception as e:
            print(f"DCF calculation error: {e}")
            return None
    
    def calculate_graham_value(
        self,
        eps: float,
        growth_rate: float,  # 年化增长率（百分比）
        aaa_yield: float = 4.5  # 当前 AAA 企业债收益率
    ) -> Optional[float]:
        """
        Graham 格雷厄姆公式
        
        内在价值 = EPS × (8.5 + 2g) × 4.4 / Y
        
        其中:
        - EPS: 每股收益
        - g: 预期年化增长率（百分比形式，如 15 代表 15%）
        - Y: AAA 企业债收益率
        """
        if eps <= 0:
            return None
        
        try:
            # 限制增长率在合理范围
            g = min(max(growth_rate, 0), 20)  # 0-20%
            
            # Graham 公式
            value = eps * (8.5 + 2 * g) * 4.4 / aaa_yield
            
            return round(value, 2)
        except Exception as e:
            print(f"Graham calculation error: {e}")
            return None
    
    def calculate_historical_pe_value(
        self,
        eps: float,
        historical_pe_median: float = 15  # 历史中位数 PE
    ) -> Optional[float]:
        """基于历史 PE 中位数的估值"""
        if eps <= 0:
            return None
        return round(eps * historical_pe_median, 2)
    
    def calculate_historical_pb_value(
        self,
        book_value: float,
        historical_pb_median: float = 2  # 历史中位数 PB
    ) -> Optional[float]:
        """基于历史 PB 中位数的估值"""
        if book_value <= 0:
            return None
        return round(book_value * historical_pb_median, 2)
    
    def calculate_margin_of_safety(
        self,
        current_price: float,
        intrinsic_value: float
    ) -> float:
        """
        计算安全边际
        
        安全边际 = (内在价值 - 当前价格) / 内在价值 × 100%
        """
        if intrinsic_value <= 0:
            return 0
        return round((intrinsic_value - current_price) / intrinsic_value * 100, 1)
    
    def get_valuation_status(self, margin_of_safety: float) -> str:
        """根据安全边际判断估值状态"""
        if margin_of_safety >= 30:
            return "🟢 显著低估（安全边际 ≥30%）"
        elif margin_of_safety >= 15:
            return "🟢 适度低估"
        elif margin_of_safety >= 0:
            return "🟡 估值合理"
        elif margin_of_safety >= -15:
            return "🟠 轻度高估"
        else:
            return "🔴 显著高估"
    
    def calculate_intrinsic_value(
        self,
        current_price: float,
        eps: float,
        free_cash_flow: float,
        shares_outstanding: float,
        growth_rate: float,
        book_value: float
    ) -> IntrinsicValueResult:
        """计算综合内在价值"""
        
        # 各种方法估值
        dcf_value = self.calculate_dcf_value(
            free_cash_flow, growth_rate / 100, 0.10, 0.03, 10, shares_outstanding
        )
        graham_value = self.calculate_graham_value(eps, growth_rate)
        pe_value = self.calculate_historical_pe_value(eps, 15)
        pb_value = self.calculate_historical_pb_value(book_value, 2)
        
        # 计算平均内在价值（取可用值的平均）
        values = [v for v in [dcf_value, graham_value, pe_value, pb_value] if v]
        avg_value = sum(values) / len(values) if values else None
        
        # 计算安全边际
        margin = self.calculate_margin_of_safety(current_price, avg_value) if avg_value else None
        
        # 估值状态
        status = self.get_valuation_status(margin) if margin else "数据不足"
        
        return IntrinsicValueResult(
            dcf_value=dcf_value,
            graham_value=graham_value,
            historical_pe_value=pe_value,
            historical_pb_value=pb_value,
            average_intrinsic_value=avg_value,
            current_price=current_price,
            margin_of_safety=margin,
            valuation_status=status
        )


class QualityAnalyzer:
    """质量因子分析器"""
    
    def analyze_profitability(
        self,
        roe: Optional[float],
        roa: Optional[float],
        profit_margin: Optional[float],
        gross_margin: Optional[float]
    ) -> int:
        """盈利能力评分 0-100"""
        score = 50
        
        if roe is not None:
            if roe >= 20:
                score += 15
            elif roe >= 15:
                score += 10
            elif roe >= 10:
                score += 5
            elif roe < 5:
                score -= 10
        
        if roa is not None:
            if roa >= 10:
                score += 10
            elif roa >= 5:
                score += 5
            elif roa < 2:
                score -= 5
        
        if profit_margin is not None:
            if profit_margin >= 20:
                score += 15
            elif profit_margin >= 10:
                score += 10
            elif profit_margin < 5:
                score -= 10
        
        if gross_margin is not None:
            if gross_margin >= 50:
                score += 10
            elif gross_margin >= 30:
                score += 5
            elif gross_margin < 20:
                score -= 5
        
        return max(0, min(100, score))
    
    def analyze_stability(
        self,
        revenue_growth_history: List[float] = None,
        profit_growth_history: List[float] = None,
        beta: Optional[float] = None
    ) -> int:
        """稳定性评分 0-100"""
        score = 50
        
        # Beta 稳定性
        if beta is not None:
            if beta < 0.8:
                score += 15  # 低波动
            elif beta < 1.2:
                score += 5   # 中等
            else:
                score -= 10  # 高波动
        
        # 收入增长稳定性（如果有历史数据）
        if revenue_growth_history and len(revenue_growth_history) >= 3:
            positive_years = sum(1 for g in revenue_growth_history if g > 0)
            if positive_years == len(revenue_growth_history):
                score += 20  # 连续正增长
            elif positive_years >= len(revenue_growth_history) * 0.7:
                score += 10
            else:
                score -= 10
        
        return max(0, min(100, score))
    
    def analyze_growth(
        self,
        revenue_growth: Optional[float],
        earnings_growth: Optional[float],
        peg: Optional[float]
    ) -> int:
        """成长性评分 0-100"""
        score = 50
        
        if revenue_growth is not None:
            if revenue_growth >= 20:
                score += 20
            elif revenue_growth >= 10:
                score += 10
            elif revenue_growth >= 5:
                score += 5
            elif revenue_growth < 0:
                score -= 15
        
        if earnings_growth is not None:
            if earnings_growth >= 25:
                score += 15
            elif earnings_growth >= 15:
                score += 10
            elif earnings_growth < 0:
                score -= 15
        
        if peg is not None:
            if peg < 1:
                score += 15  # PEG < 1 是价值投资者的甜点
            elif peg < 1.5:
                score += 5
            elif peg > 2:
                score -= 10
        
        return max(0, min(100, score))
    
    def analyze_financial_health(
        self,
        debt_to_equity: Optional[float],
        current_ratio: Optional[float],
        free_cash_flow: Optional[float]
    ) -> int:
        """财务健康评分 0-100"""
        score = 50
        
        if debt_to_equity is not None:
            if debt_to_equity < 0.3:
                score += 20  # 低负债
            elif debt_to_equity < 0.6:
                score += 10
            elif debt_to_equity < 1:
                score += 0
            else:
                score -= 15  # 高负债
        
        if current_ratio is not None:
            if current_ratio >= 2:
                score += 15
            elif current_ratio >= 1.5:
                score += 10
            elif current_ratio < 1:
                score -= 20  # 流动性风险
        
        if free_cash_flow is not None:
            if free_cash_flow > 0:
                score += 15  # 正自由现金流
            else:
                score -= 15  # 负现金流警告
        
        return max(0, min(100, score))
    
    def analyze_dividend(
        self,
        dividend_yield: Optional[float],
        payout_ratio: Optional[float]
    ) -> int:
        """分红能力评分 0-100"""
        score = 50
        
        if dividend_yield is not None:
            if dividend_yield >= 4:
                score += 20
            elif dividend_yield >= 2:
                score += 10
            elif dividend_yield > 0:
                score += 5
            else:
                score -= 5
        
        if payout_ratio is not None:
            # 合理的派息率是 30-60%
            if 30 <= payout_ratio <= 60:
                score += 15
            elif payout_ratio < 30:
                score += 5  # 保守派息，有增长空间
            elif payout_ratio > 80:
                score -= 10  # 派息压力大
        
        return max(0, min(100, score))
    
    def get_quality_grade(self, total_score: int) -> str:
        """根据总分评级"""
        if total_score >= 85:
            return "A+ (顶级质量)"
        elif total_score >= 75:
            return "A (优秀)"
        elif total_score >= 65:
            return "B+ (良好)"
        elif total_score >= 55:
            return "B (中等偏上)"
        elif total_score >= 45:
            return "C (中等)"
        elif total_score >= 35:
            return "D (较差)"
        else:
            return "F (差)"
    
    def calculate_quality_score(self, financials: Dict[str, Any]) -> QualityScore:
        """计算综合质量评分"""
        
        profitability = self.analyze_profitability(
            financials.get('roe'),
            financials.get('roa'),
            financials.get('profit_margin'),
            financials.get('gross_margin')
        )
        
        stability = self.analyze_stability(
            beta=financials.get('beta')
        )
        
        growth = self.analyze_growth(
            financials.get('revenue_growth'),
            financials.get('earnings_growth'),
            financials.get('peg')
        )
        
        financial_health = self.analyze_financial_health(
            financials.get('debt_to_equity'),
            financials.get('current_ratio'),
            financials.get('free_cashflow')
        )
        
        dividend = self.analyze_dividend(
            financials.get('dividend_yield'),
            financials.get('payout_ratio')
        )
        
        # 加权平均（盈利和财务健康权重更高）
        weights = {
            'profitability': 0.25,
            'stability': 0.15,
            'growth': 0.20,
            'financial_health': 0.25,
            'dividend': 0.15
        }
        
        total = int(
            profitability * weights['profitability'] +
            stability * weights['stability'] +
            growth * weights['growth'] +
            financial_health * weights['financial_health'] +
            dividend * weights['dividend']
        )
        
        return QualityScore(
            profitability_score=profitability,
            stability_score=stability,
            growth_score=growth,
            financial_health_score=financial_health,
            dividend_score=dividend,
            total_score=total,
            quality_grade=self.get_quality_grade(total)
        )


class TechnicalPatternAnalyzer:
    """技术形态分析器"""
    
    def identify_pattern(self, df) -> Dict[str, Any]:
        """识别 K 线形态"""
        if df is None or len(df) < 20:
            return {
                'pattern_name': '数据不足',
                'pattern_type': '中性',
                'reliability': 0
            }
        
        try:
            close = df['收盘'].astype(float) if '收盘' in df.columns else df['Close'].astype(float)
            high = df['最高'].astype(float) if '最高' in df.columns else df['High'].astype(float)
            low = df['最低'].astype(float) if '最低' in df.columns else df['Low'].astype(float)
            
            # 计算移动平均
            ma20 = close.rolling(20).mean()
            ma60 = close.rolling(60).mean() if len(close) >= 60 else None
            
            current_price = close.iloc[-1]
            ma20_val = ma20.iloc[-1]
            
            # 简单形态识别
            recent_high = high.tail(20).max()
            recent_low = low.tail(20).min()
            mid = (recent_high + recent_low) / 2
            
            # 趋势判断
            if ma60 is not None:
                ma60_val = ma60.iloc[-1]
                if current_price > ma20_val > ma60_val:
                    pattern = "上升趋势"
                    pattern_type = "看涨"
                    reliability = 70
                elif current_price < ma20_val < ma60_val:
                    pattern = "下降趋势"
                    pattern_type = "看跌"
                    reliability = 70
                else:
                    pattern = "震荡整理"
                    pattern_type = "中性"
                    reliability = 50
            else:
                if current_price > ma20_val:
                    pattern = "短期上涨"
                    pattern_type = "看涨"
                    reliability = 60
                else:
                    pattern = "短期下跌"
                    pattern_type = "看跌"
                    reliability = 60
            
            return {
                'pattern_name': pattern,
                'pattern_type': pattern_type,
                'reliability': reliability,
                'resistance': round(recent_high, 2),
                'support': round(recent_low, 2)
            }
            
        except Exception as e:
            print(f"Pattern analysis error: {e}")
            return {
                'pattern_name': '分析失败',
                'pattern_type': '中性',
                'reliability': 0
            }
    
    def calculate_support_resistance(self, df) -> Dict[str, List[float]]:
        """计算支撑位和阻力位"""
        if df is None or len(df) < 20:
            return {'resistance': [], 'support': []}
        
        try:
            high = df['最高'].astype(float) if '最高' in df.columns else df['High'].astype(float)
            low = df['最低'].astype(float) if '最低' in df.columns else df['Low'].astype(float)
            close = df['收盘'].astype(float) if '收盘' in df.columns else df['Close'].astype(float)
            
            current = close.iloc[-1]
            
            # 简单的支撑阻力计算
            resistance_levels = []
            support_levels = []
            
            # 近期高点作为阻力
            for period in [5, 10, 20]:
                if len(high) >= period:
                    level = high.tail(period).max()
                    if level > current and level not in resistance_levels:
                        resistance_levels.append(round(level, 2))
            
            # 近期低点作为支撑
            for period in [5, 10, 20]:
                if len(low) >= period:
                    level = low.tail(period).min()
                    if level < current and level not in support_levels:
                        support_levels.append(round(level, 2))
            
            return {
                'resistance': sorted(resistance_levels)[:3],
                'support': sorted(support_levels, reverse=True)[:3]
            }
            
        except Exception as e:
            return {'resistance': [], 'support': []}
    
    def calculate_atr(self, df, period: int = 14) -> Optional[float]:
        """计算 ATR（平均真实波幅）"""
        if df is None or len(df) < period + 1:
            return None
        
        try:
            high = df['最高'].astype(float) if '最高' in df.columns else df['High'].astype(float)
            low = df['最低'].astype(float) if '最低' in df.columns else df['Low'].astype(float)
            close = df['收盘'].astype(float) if '收盘' in df.columns else df['Close'].astype(float)
            
            tr1 = high - low
            tr2 = abs(high - close.shift(1))
            tr3 = abs(low - close.shift(1))
            
            tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
            atr = tr.rolling(period).mean().iloc[-1]
            
            return round(atr, 2)
        except Exception as e:
            return None
    
    def analyze_volume(self, df) -> str:
        """量能分析"""
        if df is None or len(df) < 10:
            return "数据不足"
        
        try:
            vol_col = '成交量' if '成交量' in df.columns else 'Volume'
            if vol_col not in df.columns:
                return "无成交量数据"
            
            volume = df[vol_col].astype(float)
            close = df['收盘'].astype(float) if '收盘' in df.columns else df['Close'].astype(float)
            
            recent_vol = volume.tail(5).mean()
            avg_vol = volume.tail(20).mean()
            
            price_change = (close.iloc[-1] - close.iloc[-5]) / close.iloc[-5] * 100
            vol_ratio = recent_vol / avg_vol if avg_vol > 0 else 1
            
            if price_change > 0 and vol_ratio > 1.2:
                return "放量上涨（积极信号）"
            elif price_change > 0 and vol_ratio < 0.8:
                return "缩量上涨（警惕）"
            elif price_change < 0 and vol_ratio > 1.2:
                return "放量下跌（消极信号）"
            elif price_change < 0 and vol_ratio < 0.8:
                return "缩量下跌（可能企稳）"
            else:
                return "量能平稳"
                
        except Exception as e:
            return "分析失败"
    
    def analyze(self, df) -> TechnicalPatternResult:
        """完整技术分析"""
        pattern = self.identify_pattern(df)
        levels = self.calculate_support_resistance(df)
        atr = self.calculate_atr(df)
        volume_analysis = self.analyze_volume(df)
        
        # 技术评分
        score = 50
        if pattern['pattern_type'] == '看涨':
            score += 20
        elif pattern['pattern_type'] == '看跌':
            score -= 20
        
        if '放量上涨' in volume_analysis:
            score += 15
        elif '放量下跌' in volume_analysis:
            score -= 15
        
        # 技术信号
        if score >= 65:
            signal = "买入信号"
        elif score <= 35:
            signal = "卖出信号"
        else:
            signal = "观望"
        
        return TechnicalPatternResult(
            pattern_name=pattern['pattern_name'],
            pattern_type=pattern['pattern_type'],
            pattern_reliability=pattern['reliability'],
            pattern_target=pattern.get('resistance'),
            resistance_levels=levels['resistance'],
            support_levels=levels['support'],
            atr_14=atr,
            volume_analysis=volume_analysis,
            technical_score=max(0, min(100, score)),
            technical_signal=signal
        )


# 导入 pandas 用于技术分析
import pandas as pd


# 单例实例
value_calculator = ValueInvestingCalculator()
quality_analyzer = QualityAnalyzer()
technical_pattern_analyzer = TechnicalPatternAnalyzer()
