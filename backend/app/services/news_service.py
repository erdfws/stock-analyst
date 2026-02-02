"""
News Search Service - 新闻搜索服务
使用 Tavily API 获取股票相关新闻
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel
import asyncio


class NewsItem(BaseModel):
    """新闻条目"""
    title: str
    summary: str
    source: str
    url: str
    date: Optional[str] = None
    sentiment: Optional[str] = None  # positive, negative, neutral


class NewsSearchResult(BaseModel):
    """新闻搜索结果"""
    query: str
    news: List[NewsItem]
    searched_at: str


class NewsService:
    """新闻搜索服务"""
    
    def __init__(self):
        self._client = None
        self._api_key = None
    
    async def _get_client(self):
        """获取 Tavily 客户端"""
        from app.database import get_setting
        
        api_key = await get_setting("tavily_api_key")
        if not api_key:
            return None
        
        if api_key != self._api_key:
            try:
                from tavily import TavilyClient
                self._client = TavilyClient(api_key=api_key)
                self._api_key = api_key
            except ImportError:
                print("Warning: tavily-python not installed")
                return None
            except Exception as e:
                print(f"Tavily client error: {e}")
                return None
        
        return self._client
    
    async def search_stock_news(
        self,
        stock_code: str,
        stock_name: str = "",
        max_results: int = 5
    ) -> NewsSearchResult:
        """
        搜索股票相关新闻
        
        Args:
            stock_code: 股票代码
            stock_name: 股票名称（可选，提高搜索精准度）
            max_results: 最大返回数量
        
        Returns:
            NewsSearchResult: 新闻搜索结果
        """
        client = await self._get_client()
        
        # 构建搜索查询
        if stock_name:
            query = f"{stock_name} {stock_code} 股票 最新消息"
        else:
            query = f"{stock_code} 股票 最新消息 财经"
        
        news_items = []
        
        if client:
            try:
                # 使用 Tavily 搜索
                loop = asyncio.get_event_loop()
                response = await loop.run_in_executor(
                    None,
                    lambda: client.search(
                        query=query,
                        search_depth="advanced",
                        max_results=max_results,
                        include_answer=False
                    )
                )
                
                # 解析结果
                for result in response.get('results', []):
                    news_items.append(NewsItem(
                        title=result.get('title', ''),
                        summary=result.get('content', '')[:300] + '...' if len(result.get('content', '')) > 300 else result.get('content', ''),
                        source=self._extract_source(result.get('url', '')),
                        url=result.get('url', ''),
                        date=self._extract_date(result),
                        sentiment=None  # 后续可以用 AI 分析情感
                    ))
                    
            except Exception as e:
                print(f"Tavily search error: {e}")
        
        # 如果 Tavily 没有结果，返回空列表（可以后续添加备用搜索）
        return NewsSearchResult(
            query=query,
            news=news_items,
            searched_at=datetime.now().isoformat()
        )
    
    def _extract_source(self, url: str) -> str:
        """从 URL 提取来源域名"""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            domain = parsed.netloc.replace('www.', '')
            # 常见财经网站友好名称
            source_map = {
                'eastmoney.com': '东方财富',
                'sina.com.cn': '新浪财经',
                'qq.com': '腾讯财经',
                '163.com': '网易财经',
                'reuters.com': '路透社',
                'bloomberg.com': '彭博社',
                'cnbc.com': 'CNBC',
                'wsj.com': '华尔街日报',
                'yahoo.com': 'Yahoo Finance',
                'finance.yahoo.com': 'Yahoo Finance',
            }
            return source_map.get(domain, domain)
        except:
            return url[:30]
    
    def _extract_date(self, result: dict) -> Optional[str]:
        """提取日期（如果有）"""
        # Tavily 结果可能包含 published_date
        if 'published_date' in result:
            return result['published_date']
        return None
    
    async def analyze_news_sentiment(
        self,
        news_items: List[NewsItem]
    ) -> Dict[str, Any]:
        """
        分析新闻情感倾向
        
        Returns:
            Dict 包含整体情感、利好/利空数量
        """
        if not news_items:
            return {
                "overall": "neutral",
                "positive_count": 0,
                "negative_count": 0,
                "neutral_count": 0,
                "summary": "暂无最新消息"
            }
        
        # 简单的关键词情感分析
        positive_keywords = ['上涨', '增长', '利好', '突破', '创新高', '盈利', '增持', '买入', '超预期', '回购']
        negative_keywords = ['下跌', '下降', '利空', '跌破', '创新低', '亏损', '减持', '卖出', '低于预期', '风险']
        
        positive_count = 0
        negative_count = 0
        neutral_count = 0
        
        for item in news_items:
            text = item.title + item.summary
            pos_matches = sum(1 for kw in positive_keywords if kw in text)
            neg_matches = sum(1 for kw in negative_keywords if kw in text)
            
            if pos_matches > neg_matches:
                item.sentiment = "positive"
                positive_count += 1
            elif neg_matches > pos_matches:
                item.sentiment = "negative"
                negative_count += 1
            else:
                item.sentiment = "neutral"
                neutral_count += 1
        
        # 判断整体情感
        if positive_count > negative_count:
            overall = "positive"
            summary = f"近期消息偏利好，正面消息 {positive_count} 条"
        elif negative_count > positive_count:
            overall = "negative"
            summary = f"近期消息偏利空，负面消息 {negative_count} 条"
        else:
            overall = "neutral"
            summary = "近期消息面中性"
        
        return {
            "overall": overall,
            "positive_count": positive_count,
            "negative_count": negative_count,
            "neutral_count": neutral_count,
            "summary": summary
        }


# 单例实例
news_service = NewsService()
