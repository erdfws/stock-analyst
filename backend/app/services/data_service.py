"""
Data Service - Stock data using yfinance (Yahoo Finance) + AkShare for money flow
Supports: A-shares (.SS/.SZ), HK (.HK), US stocks
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import asyncio
import os
from concurrent.futures import ThreadPoolExecutor
from app.models.schemas import MarketType, StockQuote, StockMoneyFlow

# Try to import akshare for money flow data
try:
    import akshare as ak
    AKSHARE_AVAILABLE = True
except ImportError:
    AKSHARE_AVAILABLE = False
    print("AkShare not available, money flow data will be unavailable")

# 线程池用于执行阻塞调用
executor = ThreadPoolExecutor(max_workers=4)

# 请求超时（秒）
REQUEST_TIMEOUT = 15

# 保存原始代理设置
_original_proxies = {}


def clear_proxy_for_akshare():
    """清除代理环境变量，让 AkShare 直连国内"""
    global _original_proxies
    proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'ALL_PROXY', 'all_proxy']
    _original_proxies = {}
    for var in proxy_vars:
        if var in os.environ:
            _original_proxies[var] = os.environ.pop(var)


def restore_proxy():
    """恢复代理环境变量"""
    global _original_proxies
    for var, value in _original_proxies.items():
        os.environ[var] = value
    _original_proxies = {}


async def run_in_executor(func):
    """Run blocking function in executor"""
    loop = asyncio.get_event_loop()
    try:
        return await asyncio.wait_for(
            loop.run_in_executor(executor, func),
            timeout=REQUEST_TIMEOUT
        )
    except asyncio.TimeoutError:
        print(f"Request timed out after {REQUEST_TIMEOUT}s")
        return None
    except Exception as e:
        print(f"Request failed: {e}")
        return None


class DataService:
    """Service for fetching stock data via Yahoo Finance"""
    
    def detect_market(self, code: str) -> MarketType:
        """Detect market type from stock code"""
        code = code.upper().strip()
        
        # 已有后缀的情况
        if code.endswith('.SS') or code.endswith('.SZ'):
            return MarketType.A_SHARE
        if code.endswith('.HK'):
            return MarketType.HK
        
        # 纯数字 A 股
        if code.isdigit() and len(code) == 6:
            return MarketType.A_SHARE
        
        # 5位数字 港股
        if code.isdigit() and len(code) == 5:
            return MarketType.HK
        
        # 字母开头 美股
        if code[0].isalpha():
            return MarketType.US
        
        return MarketType.A_SHARE
    
    def _get_chinese_name(self, code: str, market: MarketType, fallback_name: str) -> str:
        """Get Chinese name for A-share/HK stocks via AkShare"""
        if not AKSHARE_AVAILABLE:
            return fallback_name
        
        try:
            code_clean = code.upper().strip()
            # 去除后缀
            for suffix in ['.SS', '.SZ', '.HK']:
                code_clean = code_clean.replace(suffix, '')
            
            if market == MarketType.A_SHARE:
                # 使用 AkShare 获取 A股中文名
                clear_proxy_for_akshare()
                try:
                    # 尝试通过个股信息接口获取
                    info_df = ak.stock_individual_info_em(symbol=code_clean)
                    if info_df is not None and not info_df.empty:
                        # 查找股票简称
                        name_row = info_df[info_df['item'] == '股票简称']
                        if not name_row.empty:
                            return str(name_row.iloc[0]['value'])
                except Exception:
                    pass
                
                try:
                    # 备用：通过实时行情获取
                    df = ak.stock_zh_a_spot_em()
                    if df is not None and not df.empty:
                        match = df[df['代码'] == code_clean]
                        if not match.empty:
                            return str(match.iloc[0]['名称'])
                except Exception:
                    pass
                finally:
                    restore_proxy()
                    
            elif market == MarketType.HK:
                # 港股中文名
                clear_proxy_for_akshare()
                try:
                    df = ak.stock_hk_spot_em()
                    if df is not None and not df.empty:
                        # 港股代码补足5位
                        hk_code = code_clean.zfill(5)
                        match = df[df['代码'] == hk_code]
                        if not match.empty:
                            return str(match.iloc[0]['名称'])
                except Exception:
                    pass
                finally:
                    restore_proxy()
                    
        except Exception as e:
            print(f"Error getting Chinese name for {code}: {e}")
        
        return fallback_name
    
    def get_yahoo_symbol(self, code: str) -> str:
        """Convert stock code to Yahoo Finance symbol"""
        code = code.upper().strip()
        
        # 已有后缀直接返回
        if '.SS' in code or '.SZ' in code or '.HK' in code:
            return code
        
        market = self.detect_market(code)
        
        if market == MarketType.A_SHARE:
            # A股：上海以6开头用.SS，其他用.SZ
            if code.startswith('6'):
                return f"{code}.SS"
            else:
                return f"{code}.SZ"
        elif market == MarketType.HK:
            # 港股：补足5位并加.HK
            return f"{code.zfill(5)}.HK"
        else:
            # 美股直接返回
            return code
    
    async def get_stock_quote(self, code: str) -> Optional[StockQuote]:
        """Get real-time stock quote"""
        symbol = self.get_yahoo_symbol(code)
        market = self.detect_market(code)
        
        def fetch():
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info
                
                if not info or 'regularMarketPrice' not in info:
                    # 尝试从历史数据获取
                    hist = ticker.history(period='2d')
                    if hist.empty:
                        return None
                    
                    latest = hist.iloc[-1]
                    prev = hist.iloc[-2] if len(hist) > 1 else hist.iloc[0]
                    
                    price = float(latest['Close'])
                    prev_close = float(prev['Close'])
                    change = price - prev_close
                    change_pct = (change / prev_close * 100) if prev_close > 0 else 0
                    
                    # 获取名称 - A股/港股使用中文名
                    yahoo_name = info.get('shortName', info.get('longName', symbol))
                    if market in [MarketType.A_SHARE, MarketType.HK]:
                        stock_name = self._get_chinese_name(code, market, yahoo_name)
                    else:
                        stock_name = yahoo_name
                    
                    return StockQuote(
                        code=code,
                        name=stock_name,
                        market=market,
                        price=price,
                        change=change,
                        change_percent=change_pct,
                        volume=float(latest.get('Volume', 0)),
                        amount=0,
                        high=float(latest.get('High', price)),
                        low=float(latest.get('Low', price)),
                        open=float(latest.get('Open', price)),
                        prev_close=prev_close
                    )
                
                price = info.get('regularMarketPrice', 0)
                prev_close = info.get('regularMarketPreviousClose', price)
                change = info.get('regularMarketChange', price - prev_close)
                change_pct = info.get('regularMarketChangePercent', 0)
                
                # 获取名称 - A股/港股使用中文名
                yahoo_name = info.get('shortName', info.get('longName', symbol))
                if market in [MarketType.A_SHARE, MarketType.HK]:
                    stock_name = self._get_chinese_name(code, market, yahoo_name)
                else:
                    stock_name = yahoo_name
                
                return StockQuote(
                    code=code,
                    name=stock_name,
                    market=market,
                    price=float(price),
                    change=float(change),
                    change_percent=float(change_pct),
                    volume=float(info.get('regularMarketVolume', 0)),
                    amount=float(info.get('regularMarketVolume', 0) * price),
                    high=float(info.get('regularMarketDayHigh', price)),
                    low=float(info.get('regularMarketDayLow', price)),
                    open=float(info.get('regularMarketOpen', price)),
                    prev_close=float(prev_close)
                )
            except Exception as e:
                print(f"Error fetching quote for {symbol}: {e}")
                return None
        
        return await run_in_executor(fetch)
    
    async def get_stock_history(self, code: str, days: int = 120) -> Optional[pd.DataFrame]:
        """Get historical OHLCV data"""
        symbol = self.get_yahoo_symbol(code)
        
        def fetch():
            try:
                ticker = yf.Ticker(symbol)
                df = ticker.history(period=f"{days}d")
                if df is not None and not df.empty:
                    # 重命名列以匹配现有代码
                    df = df.rename(columns={
                        'Open': '开盘',
                        'High': '最高',
                        'Low': '最低',
                        'Close': '收盘',
                        'Volume': '成交量'
                    })
                    return df
                return None
            except Exception as e:
                print(f"Error fetching history for {symbol}: {e}")
                return None
        
        return await run_in_executor(fetch)
    
    async def get_multi_timeframe_history(self, code: str) -> Dict[str, Optional[pd.DataFrame]]:
        """Get historical data for multiple timeframes (daily, weekly, monthly)"""
        symbol = self.get_yahoo_symbol(code)
        
        def fetch():
            try:
                ticker = yf.Ticker(symbol)
                result = {}
                
                # 日线 - 120天
                daily = ticker.history(period="120d", interval="1d")
                if daily is not None and not daily.empty:
                    result['daily'] = daily
                
                # 周线 - 1年
                weekly = ticker.history(period="1y", interval="1wk")
                if weekly is not None and not weekly.empty:
                    result['weekly'] = weekly
                
                # 月线 - 3年
                monthly = ticker.history(period="3y", interval="1mo")
                if monthly is not None and not monthly.empty:
                    result['monthly'] = monthly
                
                return result
            except Exception as e:
                print(f"Error fetching multi-timeframe history for {symbol}: {e}")
                return {}
        
        return await run_in_executor(fetch)
    
    async def get_stock_money_flow(self, code: str) -> Optional[StockMoneyFlow]:
        """Get money flow data using AkShare (A-shares only)"""
        market = self.detect_market(code)
        
        # 只有 A 股有资金流向数据
        if market != MarketType.A_SHARE:
            return None
        
        if not AKSHARE_AVAILABLE:
            return None
        
        # 清理代码（移除后缀）
        clean_code = code.replace('.SS', '').replace('.SZ', '').strip()
        
        def fetch():
            try:
                # 清除代理，让 AkShare 直连国内
                clear_proxy_for_akshare()
                
                # 确定市场
                market_code = "sh" if clean_code.startswith('6') else "sz"
                
                # 获取个股资金流向
                df = ak.stock_individual_fund_flow(stock=clean_code, market=market_code)
                
                if df is None or df.empty:
                    return None
                
                latest = df.iloc[-1] if len(df) > 0 else None
                if latest is None:
                    return None
                
                # 计算5日和10日累计
                main_col = '主力净流入-净额'
                if main_col not in df.columns:
                    # 尝试其他列名
                    for col in df.columns:
                        if '主力' in col and '净' in col:
                            main_col = col
                            break
                
                main_5d = df[main_col].tail(5).sum() if len(df) >= 5 else df[main_col].sum()
                main_10d = df[main_col].tail(10).sum() if len(df) >= 10 else df[main_col].sum()
                main_today = float(latest[main_col])
                
                # 判断趋势
                if main_today > 0 and main_5d > 0:
                    trend = "主力吸筹"
                elif main_today < 0 and main_5d < 0:
                    trend = "主力出货"
                else:
                    trend = "资金震荡"
                
                # 获取主力净流入占比
                ratio_col = '主力净流入-净占比'
                if ratio_col not in df.columns:
                    for col in df.columns:
                        if '占比' in col:
                            ratio_col = col
                            break
                
                large_ratio = float(latest.get(ratio_col, 0)) if ratio_col in latest else 0
                
                return StockMoneyFlow(
                    main_net_inflow_today=main_today,
                    main_net_inflow_5d=float(main_5d),
                    main_net_inflow_10d=float(main_10d),
                    retail_net_inflow_today=-main_today * 0.5,  # 估算
                    large_order_ratio=large_ratio,
                    trend=trend
                )
            except Exception as e:
                print(f"Error fetching money flow for {clean_code}: {e}")
                return None
            finally:
                # 恢复代理设置
                restore_proxy()
        
        return await run_in_executor(fetch)
    
    async def get_stock_financials(self, code: str) -> Optional[Dict[str, Any]]:
        """Get comprehensive financial data including statements"""
        symbol = self.get_yahoo_symbol(code)
        
        def fetch():
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info or {}
                
                # 基础估值数据
                financials = {
                    # 估值指标
                    'pe_ttm': info.get('trailingPE'),
                    'pe_forward': info.get('forwardPE'),
                    'pb': info.get('priceToBook'),
                    'ps': info.get('priceToSalesTrailing12Months'),
                    'peg': info.get('pegRatio'),
                    
                    # 盈利能力
                    'roe': info.get('returnOnEquity', 0) * 100 if info.get('returnOnEquity') else None,
                    'roa': info.get('returnOnAssets', 0) * 100 if info.get('returnOnAssets') else None,
                    'profit_margin': info.get('profitMargins', 0) * 100 if info.get('profitMargins') else None,
                    'gross_margin': info.get('grossMargins', 0) * 100 if info.get('grossMargins') else None,
                    'operating_margin': info.get('operatingMargins', 0) * 100 if info.get('operatingMargins') else None,
                    
                    # 规模
                    'market_cap': info.get('marketCap'),
                    'enterprise_value': info.get('enterpriseValue'),
                    'total_revenue': info.get('totalRevenue'),
                    
                    # 增长
                    'revenue_growth': info.get('revenueGrowth', 0) * 100 if info.get('revenueGrowth') else None,
                    'earnings_growth': info.get('earningsGrowth', 0) * 100 if info.get('earningsGrowth') else None,
                    
                    # 债务与现金
                    'total_debt': info.get('totalDebt'),
                    'total_cash': info.get('totalCash'),
                    'debt_to_equity': info.get('debtToEquity'),
                    'current_ratio': info.get('currentRatio'),
                    'quick_ratio': info.get('quickRatio'),
                    
                    # 每股数据
                    'eps_ttm': info.get('trailingEps'),
                    'eps_forward': info.get('forwardEps'),
                    'book_value': info.get('bookValue'),
                    
                    # 分红
                    'dividend_yield': info.get('dividendYield', 0) * 100 if info.get('dividendYield') else None,
                    'dividend_rate': info.get('dividendRate'),
                    'payout_ratio': info.get('payoutRatio', 0) * 100 if info.get('payoutRatio') else None,
                    
                    # 其他
                    'beta': info.get('beta'),
                    'fifty_two_week_high': info.get('fiftyTwoWeekHigh'),
                    'fifty_two_week_low': info.get('fiftyTwoWeekLow'),
                    'target_mean_price': info.get('targetMeanPrice'),  # 分析师目标价
                    'recommendation': info.get('recommendationKey'),  # 分析师评级
                    'number_of_analysts': info.get('numberOfAnalystOpinions'),
                    
                    # 公司信息
                    'sector': info.get('sector'),
                    'industry': info.get('industry'),
                    'employees': info.get('fullTimeEmployees'),
                    # 公司描述 - 增加到 1500 字符以包含更多主营业务信息
                    'description': info.get('longBusinessSummary', '')[:1500] if info.get('longBusinessSummary') else None,
                    'company_name': info.get('longName') or info.get('shortName'),
                    'website': info.get('website'),
                    'country': info.get('country'),
                    'city': info.get('city'),
                }
                
                # 尝试获取财报数据 (收入表)
                try:
                    income_stmt = ticker.income_stmt
                    if income_stmt is not None and not income_stmt.empty:
                        # 获取最近4个季度/年度数据
                        revenues = []
                        net_incomes = []
                        for col in income_stmt.columns[:4]:
                            if 'Total Revenue' in income_stmt.index:
                                revenues.append(float(income_stmt.loc['Total Revenue', col]))
                            if 'Net Income' in income_stmt.index:
                                net_incomes.append(float(income_stmt.loc['Net Income', col]))
                        
                        financials['revenue_history'] = revenues[:4]
                        financials['net_income_history'] = net_incomes[:4]
                        
                        # 计算同比增长
                        if len(revenues) >= 2 and revenues[1] != 0:
                            financials['revenue_yoy'] = (revenues[0] - revenues[1]) / abs(revenues[1]) * 100
                        if len(net_incomes) >= 2 and net_incomes[1] != 0:
                            financials['net_income_yoy'] = (net_incomes[0] - net_incomes[1]) / abs(net_incomes[1]) * 100
                except Exception as e:
                    print(f"Error fetching income statement: {e}")
                
                # 尝试获取现金流量表
                try:
                    cashflow = ticker.cashflow
                    if cashflow is not None and not cashflow.empty:
                        if 'Operating Cash Flow' in cashflow.index:
                            financials['operating_cashflow'] = float(cashflow.loc['Operating Cash Flow'].iloc[0])
                        if 'Free Cash Flow' in cashflow.index:
                            financials['free_cashflow'] = float(cashflow.loc['Free Cash Flow'].iloc[0])
                except Exception as e:
                    print(f"Error fetching cashflow: {e}")
                
                return financials
                
            except Exception as e:
                print(f"Error fetching financials for {symbol}: {e}")
                return None
        
        return await run_in_executor(fetch)
    
    async def get_beta_correlation(self, code: str) -> Optional[Dict]:
        """Get beta coefficient and correlation with market index"""
        symbol = self.get_yahoo_symbol(code)
        market = self.detect_market(code)
        
        # 选择对应的市场指数
        if market == MarketType.A_SHARE:
            # A股使用沪深300 ETF 作为代理
            index_symbol = "510300.SS"  # 沪深300 ETF
        elif market == MarketType.HK:
            index_symbol = "^HSI"  # 恒生指数
        else:
            index_symbol = "^GSPC"  # S&P 500
        
        def fetch():
            try:
                import numpy as np
                
                # 获取股票历史数据
                ticker = yf.Ticker(symbol)
                info = ticker.info or {}
                
                # yfinance 直接提供 beta
                beta = info.get('beta')
                
                # 获取历史收益率计算相关性
                stock_hist = ticker.history(period="1y")
                index_hist = yf.Ticker(index_symbol).history(period="1y")
                
                correlation = None
                if not stock_hist.empty and not index_hist.empty:
                    # 计算日收益率
                    stock_returns = stock_hist['Close'].pct_change().dropna()
                    index_returns = index_hist['Close'].pct_change().dropna()
                    
                    # 对齐日期
                    common_dates = stock_returns.index.intersection(index_returns.index)
                    if len(common_dates) > 20:
                        stock_ret = stock_returns.loc[common_dates]
                        index_ret = index_returns.loc[common_dates]
                        correlation = float(np.corrcoef(stock_ret, index_ret)[0, 1])
                        
                        # 如果 yfinance 没有 beta，手动计算
                        if beta is None:
                            cov = np.cov(stock_ret, index_ret)[0, 1]
                            var = np.var(index_ret)
                            if var > 0:
                                beta = float(cov / var)
                
                # 风险等级判断
                if beta is not None:
                    if beta > 1.5:
                        risk_level = "高风险（高波动）"
                        risk_warning = "⚠️ 高β股票，大盘下跌时跌幅可能放大"
                    elif beta > 1.0:
                        risk_level = "中高风险"
                        risk_warning = "波动略高于大盘"
                    elif beta > 0.5:
                        risk_level = "中等风险"
                        risk_warning = "波动接近大盘"
                    else:
                        risk_level = "低风险（防御性）"
                        risk_warning = "✅ 低β股票，适合防御配置"
                else:
                    risk_level = "未知"
                    risk_warning = "无法计算 Beta"
                
                return {
                    "beta": round(beta, 2) if beta else None,
                    "correlation": round(correlation, 2) if correlation else None,
                    "risk_level": risk_level,
                    "risk_warning": risk_warning,
                    "index_name": "沪深300" if market == MarketType.A_SHARE else 
                                 "恒生指数" if market == MarketType.HK else "S&P 500"
                }
                
            except Exception as e:
                print(f"Error fetching beta for {symbol}: {e}")
                return None
        
        return await run_in_executor(fetch)
    
    async def get_market_sentiment(self) -> Optional[Dict]:
        """Get market sentiment indicators (VIX, Fear & Greed proxy)"""
        def fetch():
            try:
                import numpy as np
                
                # 获取 VIX 指数
                vix = yf.Ticker("^VIX")
                vix_hist = vix.history(period="5d")
                vix_current = float(vix_hist['Close'].iloc[-1]) if not vix_hist.empty else None
                
                # 获取主要指数的 RSI 作为情绪代理
                spy = yf.Ticker("SPY")
                spy_hist = spy.history(period="3mo")
                
                fear_greed_score = 50  # 默认中性
                if not spy_hist.empty and len(spy_hist) > 14:
                    # 计算 RSI 作为情绪指标
                    delta = spy_hist['Close'].diff()
                    gain = delta.where(delta > 0, 0).rolling(window=14).mean()
                    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
                    rs = gain / loss
                    rsi = 100 - (100 / (1 + rs)).iloc[-1]
                    
                    # RSI 转换为 Fear & Greed (0-100)
                    fear_greed_score = int(rsi)
                    
                    # 结合 VIX 调整
                    if vix_current:
                        if vix_current > 30:
                            fear_greed_score = max(0, fear_greed_score - 20)
                        elif vix_current < 15:
                            fear_greed_score = min(100, fear_greed_score + 10)
                
                # 情绪等级判断
                if fear_greed_score >= 75:
                    sentiment_level = "极度贪婪"
                    sentiment_color = "red"
                    timing_advice = "⚠️ 市场过热，不宜追高，考虑减仓"
                elif fear_greed_score >= 55:
                    sentiment_level = "贪婪"
                    sentiment_color = "orange"
                    timing_advice = "市场乐观，注意风险控制"
                elif fear_greed_score >= 45:
                    sentiment_level = "中性"
                    sentiment_color = "gray"
                    timing_advice = "市场平稳，按计划操作"
                elif fear_greed_score >= 25:
                    sentiment_level = "恐惧"
                    sentiment_color = "lightgreen"
                    timing_advice = "✅ 市场谨慎，可考虑逢低布局"
                else:
                    sentiment_level = "极度恐惧"
                    sentiment_color = "green"
                    timing_advice = "🔥 极端恐惧，价值投资者的好时机"
                
                return {
                    "fear_greed_score": fear_greed_score,
                    "sentiment_level": sentiment_level,
                    "sentiment_color": sentiment_color,
                    "vix": round(vix_current, 2) if vix_current else None,
                    "vix_status": "高波动" if vix_current and vix_current > 25 else 
                                 "正常" if vix_current and vix_current <= 25 else "未知",
                    "timing_advice": timing_advice
                }
                
            except Exception as e:
                print(f"Error fetching market sentiment: {e}")
                return None
        
        return await run_in_executor(fetch)
    
    async def get_catalyst_calendar(self, code: str) -> Optional[Dict]:
        """Get upcoming catalysts and important dates"""
        symbol = self.get_yahoo_symbol(code)
        
        def fetch():
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info or {}
                calendar = None
                
                # 尝试获取财报日程
                try:
                    calendar = ticker.calendar
                except:
                    pass
                
                catalysts = []
                
                # 财报日期
                if calendar is not None and hasattr(calendar, 'get'):
                    earnings_date = calendar.get('Earnings Date')
                    if earnings_date:
                        if isinstance(earnings_date, list) and len(earnings_date) > 0:
                            catalysts.append({
                                "date": str(earnings_date[0])[:10],
                                "event": "财报发布",
                                "impact": "高",
                                "emoji": "📊"
                            })
                        elif hasattr(earnings_date, 'strftime'):
                            catalysts.append({
                                "date": earnings_date.strftime('%Y-%m-%d'),
                                "event": "财报发布",
                                "impact": "高",
                                "emoji": "📊"
                            })
                
                # 分红日期
                ex_dividend = info.get('exDividendDate')
                if ex_dividend:
                    from datetime import datetime
                    div_date = datetime.fromtimestamp(ex_dividend)
                    if div_date > datetime.now():
                        catalysts.append({
                            "date": div_date.strftime('%Y-%m-%d'),
                            "event": "除息日",
                            "impact": "中",
                            "emoji": "💰"
                        })
                
                # 期权到期日（每月第三个周五）
                from datetime import datetime, timedelta
                today = datetime.now()
                # 找下个月第三个周五
                next_month = today.replace(day=1) + timedelta(days=32)
                next_month = next_month.replace(day=1)
                first_friday = next_month + timedelta(days=(4 - next_month.weekday() + 7) % 7)
                third_friday = first_friday + timedelta(days=14)
                
                catalysts.append({
                    "date": third_friday.strftime('%Y-%m-%d'),
                    "event": "期权到期日",
                    "impact": "中",
                    "emoji": "📅"
                })
                
                # 按日期排序
                catalysts.sort(key=lambda x: x['date'])
                
                return {
                    "upcoming_catalysts": catalysts[:5],  # 最多5个
                    "has_earnings_soon": any(c['event'] == '财报发布' for c in catalysts),
                    "next_event": catalysts[0] if catalysts else None
                }
                
            except Exception as e:
                print(f"Error fetching catalyst calendar for {symbol}: {e}")
                return None
        
        return await run_in_executor(fetch)
    
    async def get_industry_comparison(self, code: str) -> Optional[Dict[str, Any]]:
        """Get industry comparison data - compare with sector peers"""
        symbol = self.get_yahoo_symbol(code)
        
        def fetch():
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info or {}
                
                sector = info.get('sector')
                industry = info.get('industry')
                
                if not sector:
                    return None
                
                # 当前股票的估值数据
                current_pe = info.get('trailingPE')
                current_pb = info.get('priceToBook')
                current_ps = info.get('priceToSalesTrailing12Months')
                current_roe = info.get('returnOnEquity', 0) * 100 if info.get('returnOnEquity') else None
                current_profit_margin = info.get('profitMargins', 0) * 100 if info.get('profitMargins') else None
                
                # 行业平均数据（使用 sector/industry 相关 ETF 或代表性公司）
                # 这里使用 yfinance 的 sector 信息和一些经验估算
                sector_benchmarks = {
                    'Technology': {'avg_pe': 25, 'avg_pb': 5, 'avg_roe': 18, 'avg_margin': 15},
                    'Financial Services': {'avg_pe': 12, 'avg_pb': 1.2, 'avg_roe': 12, 'avg_margin': 25},
                    'Healthcare': {'avg_pe': 20, 'avg_pb': 4, 'avg_roe': 15, 'avg_margin': 12},
                    'Consumer Cyclical': {'avg_pe': 18, 'avg_pb': 3, 'avg_roe': 14, 'avg_margin': 8},
                    'Consumer Defensive': {'avg_pe': 22, 'avg_pb': 4, 'avg_roe': 20, 'avg_margin': 10},
                    'Industrials': {'avg_pe': 18, 'avg_pb': 3, 'avg_roe': 13, 'avg_margin': 8},
                    'Energy': {'avg_pe': 10, 'avg_pb': 1.5, 'avg_roe': 12, 'avg_margin': 10},
                    'Basic Materials': {'avg_pe': 12, 'avg_pb': 2, 'avg_roe': 10, 'avg_margin': 8},
                    'Utilities': {'avg_pe': 18, 'avg_pb': 1.8, 'avg_roe': 10, 'avg_margin': 12},
                    'Real Estate': {'avg_pe': 35, 'avg_pb': 2, 'avg_roe': 8, 'avg_margin': 30},
                    'Communication Services': {'avg_pe': 18, 'avg_pb': 3, 'avg_roe': 12, 'avg_margin': 15},
                }
                
                benchmark = sector_benchmarks.get(sector, {'avg_pe': 20, 'avg_pb': 3, 'avg_roe': 15, 'avg_margin': 10})
                
                # 计算相对估值
                def get_percentile(current, avg):
                    if current is None or avg is None or avg == 0:
                        return None
                    ratio = current / avg
                    if ratio < 0.5:
                        return "极低（便宜）"
                    elif ratio < 0.8:
                        return "偏低"
                    elif ratio < 1.2:
                        return "中等"
                    elif ratio < 1.5:
                        return "偏高"
                    else:
                        return "极高（贵）"
                
                return {
                    'sector': sector,
                    'industry': industry,
                    # 当前股票
                    'current': {
                        'pe': current_pe,
                        'pb': current_pb,
                        'ps': current_ps,
                        'roe': current_roe,
                        'profit_margin': current_profit_margin
                    },
                    # 行业平均
                    'sector_avg': {
                        'pe': benchmark['avg_pe'],
                        'pb': benchmark['avg_pb'],
                        'roe': benchmark['avg_roe'],
                        'profit_margin': benchmark['avg_margin']
                    },
                    # 相对定位
                    'valuation_level': {
                        'pe_level': get_percentile(current_pe, benchmark['avg_pe']),
                        'pb_level': get_percentile(current_pb, benchmark['avg_pb']),
                        'roe_level': get_percentile(current_roe, benchmark['avg_roe']) if current_roe else None,
                        'margin_level': get_percentile(current_profit_margin, benchmark['avg_margin']) if current_profit_margin else None
                    },
                    # 综合评估
                    'valuation_summary': self._get_valuation_summary(current_pe, current_pb, benchmark)
                }
                
            except Exception as e:
                print(f"Error fetching industry comparison for {symbol}: {e}")
                return None
        
        return await run_in_executor(fetch)
    
    def _get_valuation_summary(self, pe, pb, benchmark):
        """Generate valuation summary based on comparison"""
        if pe is None and pb is None:
            return "估值数据不足"
        
        score = 0
        reasons = []
        
        if pe is not None:
            pe_ratio = pe / benchmark['avg_pe']
            if pe_ratio < 0.7:
                score += 2
                reasons.append(f"PE低于行业均值30%以上")
            elif pe_ratio < 0.9:
                score += 1
                reasons.append(f"PE略低于行业均值")
            elif pe_ratio > 1.3:
                score -= 1
                reasons.append(f"PE高于行业均值30%以上")
        
        if pb is not None:
            pb_ratio = pb / benchmark['avg_pb']
            if pb_ratio < 0.7:
                score += 1
                reasons.append(f"PB估值偏低")
            elif pb_ratio > 1.5:
                score -= 1
                reasons.append(f"PB估值偏高")
        
        if score >= 2:
            return f"估值偏低，可能存在投资机会。{'; '.join(reasons)}"
        elif score <= -1:
            return f"估值偏高，需警惕风险。{'; '.join(reasons)}"
        else:
            return f"估值处于合理区间。{'; '.join(reasons) if reasons else ''}"
    
    async def get_institutional_holdings(self, code: str) -> Optional[Dict]:
        """Get institutional holdings data (top 10 shareholders, northbound funds)"""
        market = self.detect_market(code)
        
        # Only A-shares have this data via AkShare
        if market != MarketType.A_SHARE:
            return None
        
        if not AKSHARE_AVAILABLE:
            return None
        
        # 提取纯股票代码
        pure_code = code.split('.')[0]
        
        def fetch():
            try:
                clear_proxy_for_akshare()
                
                result = {
                    "top_shareholders": [],
                    "northbound_holding": None,
                    "institutional_summary": ""
                }
                
                # 尝试获取前十大流通股东
                try:
                    # 获取股东数据
                    holders = ak.stock_gdfx_free_holding_detail_em(symbol=pure_code)
                    if holders is not None and not holders.empty:
                        # 取最新一期的前10大股东
                        latest = holders.head(10)
                        for _, row in latest.iterrows():
                            result["top_shareholders"].append({
                                "name": str(row.get('股东名称', '')),
                                "shares": float(row.get('持股数量', 0)) if pd.notna(row.get('持股数量')) else 0,
                                "ratio": float(row.get('持股比例', 0)) if pd.notna(row.get('持股比例')) else 0,
                                "change": str(row.get('变动情况', ''))
                            })
                except Exception as e:
                    print(f"Top shareholders error: {e}")
                
                # 尝试获取北上资金持仓
                try:
                    # 沪深港通持股
                    northbound = ak.stock_hsgt_individual_em(symbol=pure_code)
                    if northbound is not None and not northbound.empty:
                        latest = northbound.iloc[-1]
                        prev = northbound.iloc[-2] if len(northbound) > 1 else None
                        
                        current_shares = float(latest.get('持股数量', 0))
                        prev_shares = float(prev.get('持股数量', 0)) if prev is not None else current_shares
                        change = current_shares - prev_shares
                        
                        result["northbound_holding"] = {
                            "shares": current_shares,
                            "ratio": float(latest.get('持股比例', 0)),
                            "market_value": float(latest.get('持股市值', 0)),
                            "change": change,
                            "change_percent": round((change / prev_shares * 100), 2) if prev_shares > 0 else 0,
                            "trend": "增持" if change > 0 else "减持" if change < 0 else "持平"
                        }
                except Exception as e:
                    print(f"Northbound holding error: {e}")
                
                # 生成摘要
                has_data = result["top_shareholders"] or result["northbound_holding"]
                if not has_data:
                    result["institutional_summary"] = "暂无机构持仓数据"
                else:
                    summary_parts = []
                    if result["northbound_holding"]:
                        nb = result["northbound_holding"]
                        summary_parts.append(f"北上资金{nb['trend']}（{nb['change_percent']:+.2f}%）")
                    if result["top_shareholders"]:
                        # 统计增减持
                        increase = len([s for s in result["top_shareholders"] if '增' in s.get('change', '')])
                        decrease = len([s for s in result["top_shareholders"] if '减' in s.get('change', '')])
                        if increase > decrease:
                            summary_parts.append("大股东增持居多")
                        elif decrease > increase:
                            summary_parts.append("大股东减持居多")
                    result["institutional_summary"] = "；".join(summary_parts) if summary_parts else "机构持仓稳定"
                
                return result
                
            except Exception as e:
                print(f"Error fetching institutional holdings for {code}: {e}")
                return None
            finally:
                restore_proxy()
        
        return await run_in_executor(fetch)
    
    async def get_market_indices(self) -> List[Dict]:
        """Get major market indices"""
        # 可用的指数符号 (上证指数在 Yahoo 已不可用)
        indices = [
            ('^HSI', '恒生指数'),
            ('^IXIC', '纳斯达克'),
            ('^GSPC', '标普500'),
            ('^DJI', '道琼斯'),
            ('000001.SS', '上证指数'),  # 用上证ETF代替
        ]
        
        def fetch():
            results = []
            for symbol, name in indices:
                try:
                    ticker = yf.Ticker(symbol)
                    info = ticker.info
                    
                    if info and 'regularMarketPrice' in info:
                        results.append({
                            'code': symbol,
                            'name': name,
                            'price': info.get('regularMarketPrice', 0),
                            'change': info.get('regularMarketChange', 0),
                            'change_percent': info.get('regularMarketChangePercent', 0),
                            'volume': info.get('regularMarketVolume', 0)
                        })
                    else:
                        # 从历史数据获取
                        hist = ticker.history(period='2d')
                        if not hist.empty:
                            latest = hist.iloc[-1]
                            prev = hist.iloc[-2] if len(hist) > 1 else hist.iloc[0]
                            price = float(latest['Close'])
                            prev_close = float(prev['Close'])
                            results.append({
                                'code': symbol,
                                'name': name,
                                'price': price,
                                'change': price - prev_close,
                                'change_percent': (price - prev_close) / prev_close * 100 if prev_close else 0,
                                'volume': float(latest.get('Volume', 0))
                            })
                except Exception as e:
                    print(f"Error fetching index {symbol}: {e}")
            return results
        
        return await run_in_executor(fetch) or []
    
    async def get_multiple_quotes(self, codes: List[str]) -> List[StockQuote]:
        """Get quotes for multiple stocks"""
        results = []
        for code in codes:
            quote = await self.get_stock_quote(code)
            if quote:
                results.append(quote)
        return results


# Singleton instance
data_service = DataService()
