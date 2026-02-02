"""
Technical Indicator Service
Calculates MA, MACD, RSI, KDJ and other indicators
"""
import pandas as pd
import numpy as np
from typing import Optional
from app.models.schemas import TechnicalIndicators

class IndicatorService:
    """Service for calculating technical indicators"""
    
    def calculate_ma(self, prices: pd.Series, period: int) -> pd.Series:
        """Calculate Simple Moving Average"""
        return prices.rolling(window=period).mean()
    
    def calculate_ema(self, prices: pd.Series, period: int) -> pd.Series:
        """Calculate Exponential Moving Average"""
        return prices.ewm(span=period, adjust=False).mean()
    
    def calculate_macd(self, prices: pd.Series, 
                       fast: int = 12, slow: int = 26, signal: int = 9):
        """Calculate MACD (Moving Average Convergence Divergence)"""
        ema_fast = self.calculate_ema(prices, fast)
        ema_slow = self.calculate_ema(prices, slow)
        macd_line = ema_fast - ema_slow
        signal_line = self.calculate_ema(macd_line, signal)
        histogram = macd_line - signal_line
        return macd_line, signal_line, histogram
    
    def calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate Relative Strength Index"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def calculate_kdj(self, high: pd.Series, low: pd.Series, close: pd.Series, 
                      n: int = 9, m1: int = 3, m2: int = 3):
        """Calculate KDJ Indicator"""
        lowest_low = low.rolling(window=n).min()
        highest_high = high.rolling(window=n).max()
        
        rsv = (close - lowest_low) / (highest_high - lowest_low) * 100
        rsv = rsv.fillna(50)
        
        k = rsv.ewm(alpha=1/m1, adjust=False).mean()
        d = k.ewm(alpha=1/m2, adjust=False).mean()
        j = 3 * k - 2 * d
        
        return k, d, j
    
    # ===== 新增：交易理念指标计算 =====
    
    def calculate_bias(self, current_price: float, ma_value: float) -> float:
        """
        计算乖离率 (Bias)
        公式：(现价 - MA) / MA × 100%
        
        交易理念：
        - 乖离率 < 2%：最佳买点区间
        - 乖离率 2-5%：可小仓介入
        - 乖离率 > 5%：严禁追高！
        """
        if ma_value == 0:
            return 0
        return round((current_price - ma_value) / ma_value * 100, 2)
    
    def get_ma_alignment(self, price: float, ma5: float, ma10: float, ma20: float) -> str:
        """
        判断均线排列状态
        
        交易理念：
        - 多头排列（MA5 > MA10 > MA20）：只做多头排列的股票
        - 空头排列：坚决不碰
        - 缠绕：等待方向明确
        """
        if price > ma5 > ma10 > ma20:
            return "多头排列"
        elif price < ma5 < ma10 < ma20:
            return "空头排列"
        elif abs(ma5 - ma10) / ma10 < 0.01 and abs(ma10 - ma20) / ma20 < 0.01:
            return "缠绕"
        elif ma5 > ma10 > ma20:
            return "多头排列（回踩）"
        elif ma5 < ma10 < ma20:
            return "空头排列（反弹）"
        else:
            return "震荡整理"
    
    def calculate_volume_ratio(self, df: pd.DataFrame) -> float:
        """
        计算量比
        公式：当日成交量 / 过去5日平均成交量
        
        判断标准：
        - 量比 < 0.5：缩量
        - 量比 0.5-1.5：正常
        - 量比 1.5-2.5：温和放量
        - 量比 > 2.5：明显放量
        - 量比 > 5：异常放量
        """
        if len(df) < 6:
            return 1.0
        
        # 获取成交量列
        vol_col = 'volume' if 'volume' in df.columns else 'Volume'
        if vol_col not in df.columns:
            for col in df.columns:
                if 'vol' in col.lower() or '成交量' in col:
                    vol_col = col
                    break
        
        if vol_col not in df.columns:
            return 1.0
        
        volume = df[vol_col].astype(float)
        today_vol = volume.iloc[-1]
        avg_vol_5d = volume.iloc[-6:-1].mean()  # 过去5天的平均
        
        if avg_vol_5d == 0:
            return 1.0
        
        return round(today_vol / avg_vol_5d, 2)
    
    def calculate_trend_strength(self, price: float, ma5: float, ma10: float, ma20: float,
                                  macd: float, macd_signal: float, rsi: float,
                                  volume_ratio: float, bias_ma5: float) -> int:
        """
        计算趋势强度评分 (0-100)
        综合多个指标判断当前趋势的强弱
        """
        score = 50  # 基础分
        
        # 均线得分 (最高 ±20)
        if price > ma5 > ma10 > ma20:
            score += 20
        elif price < ma5 < ma10 < ma20:
            score -= 20
        elif price > ma5 > ma10:
            score += 10
        elif price < ma5 < ma10:
            score -= 10
        
        # MACD得分 (最高 ±15)
        if macd > macd_signal and macd > 0:
            score += 15
        elif macd < macd_signal and macd < 0:
            score -= 15
        elif macd > macd_signal:
            score += 8
        elif macd < macd_signal:
            score -= 8
        
        # RSI得分 (最高 ±10)
        if 40 < rsi < 60:
            score += 5  # 健康区间
        elif rsi > 70:
            score -= 10  # 超买风险
        elif rsi < 30:
            score += 10  # 超卖机会
        
        # 量比得分 (最高 ±5)
        if 1.0 < volume_ratio < 2.0:
            score += 5  # 温和放量
        elif volume_ratio > 3.0:
            score -= 5  # 异常放量可能见顶
        
        # 乖离率惩罚 (最高 -10)
        if bias_ma5 > 5:
            score -= 10  # 严禁追高
        elif bias_ma5 > 3:
            score -= 5
        
        return max(0, min(100, score))
    
    def get_buy_signal(self, price: float, ma5: float, ma10: float, ma20: float, 
                       bias_ma5: float, volume_ratio: float) -> str:
        """
        判断买入信号状态
        
        基于交易理念：
        - 最佳买点：缩量回踩 MA5 获支撑，乖离率 < 2%
        - 次优买点：回踩 MA10 获支撑，乖离率 < 3%
        - 观望：趋势不明或回踩 MA20
        - 严禁追高：乖离率 > 5%
        """
        # 首先检查是否严禁追高
        if bias_ma5 > 5:
            return "🚫 严禁追高"
        
        # 检查均线排列
        is_bullish = ma5 > ma10 > ma20
        
        if not is_bullish:
            return "⚠️ 观望（非多头排列）"
        
        # 判断买点
        ma5_distance = (price - ma5) / ma5 * 100
        ma10_distance = (price - ma10) / ma10 * 100
        
        # 最佳买点：回踩MA5附近，缩量
        if -1 <= ma5_distance <= 2 and volume_ratio < 1.2:
            return "✅ 最佳买点（回踩MA5）"
        elif -1 <= ma5_distance <= 2:
            return "✅ 买入区间（接近MA5）"
        
        # 次优买点：回踩MA10附近
        if -1 <= ma10_distance <= 3:
            return "🟡 次优买点（回踩MA10）"
        
        # 乖离率检查
        if bias_ma5 > 3:
            return "⚠️ 观望（乖离偏大）"
        
        return "🟢 可介入"
    
    def calculate_all(self, df: pd.DataFrame) -> Optional[TechnicalIndicators]:
        """Calculate all technical indicators from OHLCV data"""
        if df is None or df.empty or len(df) < 30:
            return None
        
        try:
            # Normalize column names (AkShare uses Chinese column names)
            col_mapping = {
                '收盘': 'close',
                '开盘': 'open', 
                '最高': 'high',
                '最低': 'low',
                '成交量': 'volume'
            }
            
            # Try to map columns
            for cn, en in col_mapping.items():
                if cn in df.columns:
                    df = df.rename(columns={cn: en})
            
            close = df['close'].astype(float)
            high = df['high'].astype(float)
            low = df['low'].astype(float)
            current_price = close.iloc[-1]
            
            # Moving Averages
            ma5 = self.calculate_ma(close, 5).iloc[-1]
            ma10 = self.calculate_ma(close, 10).iloc[-1]
            ma20 = self.calculate_ma(close, 20).iloc[-1]
            ma60 = self.calculate_ma(close, 60).iloc[-1] if len(close) >= 60 else None
            
            # MACD
            macd, macd_signal, macd_hist = self.calculate_macd(close)
            macd_val = macd.iloc[-1]
            macd_signal_val = macd_signal.iloc[-1]
            
            # RSI
            rsi = self.calculate_rsi(close)
            rsi_val = rsi.iloc[-1]
            
            # KDJ
            k, d, j = self.calculate_kdj(high, low, close)
            
            # ===== 新增：交易理念指标 =====
            # 乖离率
            bias_ma5 = self.calculate_bias(current_price, ma5)
            bias_ma10 = self.calculate_bias(current_price, ma10)
            bias_ma20 = self.calculate_bias(current_price, ma20)
            
            # 均线排列状态
            ma_alignment = self.get_ma_alignment(current_price, ma5, ma10, ma20)
            
            # 量比
            volume_ratio = self.calculate_volume_ratio(df)
            
            # 趋势强度
            trend_strength = self.calculate_trend_strength(
                current_price, ma5, ma10, ma20,
                macd_val, macd_signal_val, rsi_val,
                volume_ratio, bias_ma5
            )
            
            # 买入信号
            buy_signal = self.get_buy_signal(
                current_price, ma5, ma10, ma20,
                bias_ma5, volume_ratio
            )
            
            return TechnicalIndicators(
                # 基础均线
                ma5=round(ma5, 2),
                ma10=round(ma10, 2),
                ma20=round(ma20, 2),
                ma60=round(ma60, 2) if ma60 else None,
                # MACD
                macd=round(macd_val, 4),
                macd_signal=round(macd_signal_val, 4),
                macd_hist=round(macd_hist.iloc[-1], 4),
                # RSI & KDJ
                rsi=round(rsi_val, 2),
                kdj_k=round(k.iloc[-1], 2),
                kdj_d=round(d.iloc[-1], 2),
                kdj_j=round(j.iloc[-1], 2),
                # 新增：交易理念指标
                bias_ma5=bias_ma5,
                bias_ma10=bias_ma10,
                bias_ma20=bias_ma20,
                ma_alignment=ma_alignment,
                volume_ratio=volume_ratio,
                trend_strength=trend_strength,
                buy_signal=buy_signal
            )
            
        except Exception as e:
            print(f"Error calculating indicators: {e}")
            return None
    
    def get_signal_summary(self, indicators: TechnicalIndicators, current_price: float) -> dict:
        """Generate a summary of technical signals"""
        signals = []
        
        # MA signals
        if current_price > indicators.ma5 > indicators.ma10 > indicators.ma20:
            signals.append(("MA", "多头排列", "bullish"))
        elif current_price < indicators.ma5 < indicators.ma10 < indicators.ma20:
            signals.append(("MA", "空头排列", "bearish"))
        else:
            signals.append(("MA", "震荡", "neutral"))
        
        # MACD signal
        if indicators.macd > indicators.macd_signal and indicators.macd_hist > 0:
            signals.append(("MACD", "金叉", "bullish"))
        elif indicators.macd < indicators.macd_signal and indicators.macd_hist < 0:
            signals.append(("MACD", "死叉", "bearish"))
        else:
            signals.append(("MACD", "中性", "neutral"))
        
        # RSI signal
        if indicators.rsi > 70:
            signals.append(("RSI", "超买", "bearish"))
        elif indicators.rsi < 30:
            signals.append(("RSI", "超卖", "bullish"))
        else:
            signals.append(("RSI", "正常", "neutral"))
        
        # KDJ signal
        if indicators.kdj_k > indicators.kdj_d and indicators.kdj_j > indicators.kdj_k:
            signals.append(("KDJ", "金叉向上", "bullish"))
        elif indicators.kdj_k < indicators.kdj_d and indicators.kdj_j < indicators.kdj_k:
            signals.append(("KDJ", "死叉向下", "bearish"))
        else:
            signals.append(("KDJ", "震荡", "neutral"))
        
        # Count signals
        bullish_count = sum(1 for s in signals if s[2] == "bullish")
        bearish_count = sum(1 for s in signals if s[2] == "bearish")
        
        if bullish_count >= 3:
            overall = "强势看多"
        elif bullish_count > bearish_count:
            overall = "偏多"
        elif bearish_count >= 3:
            overall = "强势看空"
        elif bearish_count > bullish_count:
            overall = "偏空"
        else:
            overall = "震荡"
        
        return {
            "signals": signals,
            "overall": overall,
            "bullish_count": bullish_count,
            "bearish_count": bearish_count
        }
    
    def analyze_multi_timeframe(self, timeframe_data: dict) -> dict:
        """Analyze trend across multiple timeframes (daily, weekly, monthly)"""
        result = {
            'daily': None,
            'weekly': None,
            'monthly': None,
            'alignment': None,
            'recommendation': None
        }
        
        trends = []
        
        for tf_name, df in timeframe_data.items():
            if df is None or df.empty or len(df) < 20:
                continue
            
            try:
                close = df['Close'].astype(float)
                
                # 计算均线
                ma5 = close.rolling(5).mean().iloc[-1]
                ma20 = close.rolling(20).mean().iloc[-1]
                current_price = close.iloc[-1]
                
                # 判断趋势
                if current_price > ma5 > ma20:
                    trend = "上涨"
                    trend_score = 1
                elif current_price < ma5 < ma20:
                    trend = "下跌"
                    trend_score = -1
                else:
                    trend = "震荡"
                    trend_score = 0
                
                # 计算动量
                if len(close) >= 20:
                    momentum_20d = (current_price / close.iloc[-20] - 1) * 100
                else:
                    momentum_20d = 0
                
                tf_result = {
                    'trend': trend,
                    'trend_score': trend_score,
                    'price': current_price,
                    'ma5': round(ma5, 2),
                    'ma20': round(ma20, 2),
                    'momentum': round(momentum_20d, 2)
                }
                
                result[tf_name] = tf_result
                trends.append((tf_name, trend_score))
                
            except Exception as e:
                print(f"Error analyzing {tf_name}: {e}")
                continue
        
        # 判断多周期共振
        if len(trends) >= 2:
            total_score = sum(t[1] for t in trends)
            
            if total_score >= 2:
                result['alignment'] = "多周期共振上涨"
                result['recommendation'] = "多周期趋势向上，可考虑做多"
            elif total_score <= -2:
                result['alignment'] = "多周期共振下跌"
                result['recommendation'] = "多周期趋势向下，建议观望或减仓"
            elif total_score > 0:
                result['alignment'] = "短线偏多"
                result['recommendation'] = "短线有机会，但需注意中长期压力"
            elif total_score < 0:
                result['alignment'] = "短线偏空"
                result['recommendation'] = "短线承压，等待趋势确认"
            else:
                result['alignment'] = "多空分歧"
                result['recommendation'] = "周期间信号不一致，建议等待明确信号"
        
        return result


# Singleton instance
indicator_service = IndicatorService()
