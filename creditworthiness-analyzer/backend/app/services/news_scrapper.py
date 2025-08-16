# ================================================================
# FILE: backend/app/services/news_scraper.py
# ================================================================
import asyncio
import aiohttp
import requests
from typing import List, Dict, Optional
import logging
from datetime import datetime, timedelta
import time
from concurrent.futures import ThreadPoolExecutor

from app.services.gpt_analyzer import GPTCreditworthinessAnalyzer
from app.models.schemas import RelevanceLevel
from app.core.config import settings

logger = logging.getLogger(__name__)

class NewsAPIScraper:
    def __init__(self):
        if not settings.NEWSAPI_KEY:
            raise ValueError("NewsAPI key not configured")
        
        self.newsapi_key = settings.NEWSAPI_KEY
        self.base_url = "https://newsapi.org/v2"
        self.gpt_analyzer = GPTCreditworthinessAnalyzer()
        
        self.financial_queries = [
            "financial earnings", "credit rating", "debt default", "bankruptcy filing",
            "financial results", "revenue decline", "profit loss", "cash flow",
            "liquidity crisis", "bond issuance", "credit downgrade", "financial restructuring",
            "quarterly earnings", "annual report", "SEC filing", "regulatory action",
            "compliance violation", "market volatility", "economic outlook", "industry trends"
        ]
    
    async def search_news(self, query: str, days_back: int = 7, page_size: int = 100) -> List[Dict]:
        """Search for news articles using NewsAPI"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        params = {
            'q': query,
            'apiKey': self.newsapi_key,
            'language': 'en',
            'sortBy': 'publishedAt',
            'pageSize': min(page_size, 100),
            'from': start_date.strftime('%Y-%m-%d'),
            'to': end_date.strftime('%Y-%m-%d')
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.base_url}/everything", params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data['status'] == 'ok':
                            articles = []
                            for article in data.get('articles', []):
                                if article.get('content') and article.get('content') != '[Removed]':
                                    articles.append({
                                        'title': article.get('title', ''),
                                        'content': article.get('content', ''),
                                        'description': article.get('description', ''),
                                        'url': article.get('url', ''),
                                        'source': article.get('source', {}).get('name', ''),
                                        'published_at': article.get('publishedAt', ''),
                                        'author': article.get('author', ''),
                                        'query_used': query
                                    })
                            
                            logger.info(f"Found {len(articles)} articles for query: {query}")
                            return articles
                    else:
                        logger.error(f"NewsAPI error: {response.status}")
                        return []
        except Exception as e:
            logger.error(f"Error fetching news for query '{query}': {e}")
            return []
    
    async def scrape_comprehensive_news(self, days_back: int = 7, articles_per_query: int = 50) -> List[Dict]:
        """Scrape comprehensive financial news"""
        all_articles = []
        seen_urls = set()
        
        logger.info(f"Starting comprehensive scraping with {len(self.financial_queries)} queries")
        
        # Use semaphore to limit concurrent requests
        semaphore = asyncio.Semaphore(5)
        
        async def fetch_query(query):
            async with semaphore:
                await asyncio.sleep(0.2)  # Rate limiting
                return await self.search_news(query, days_back, articles_per_query)
        
        # Fetch all queries concurrently
        tasks = [fetch_query(query) for query in self.financial_queries]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        for result in results:
            if isinstance(result, list):
                for article in result:
                    url = article.get('url', '')
                    if url and url not in seen_urls:
                        seen_urls.add(url)
                        all_articles.append(article)
        
        logger.info(f"Total unique articles scraped: {len(all_articles)}")
        return all_articles
    
    async def analyze_and_filter_articles(self, articles: List[Dict], 
                                        min_relevance: RelevanceLevel = RelevanceLevel.LOW) -> List[Dict]:
        """Analyze articles with GPT and filter by relevance"""
        logger.info(f"Starting GPT analysis of {len(articles)} articles")
        
        relevant_articles = []
        batch_size = settings.BATCH_SIZE
        
        for i in range(0, len(articles), batch_size):
            batch = articles[i:i + batch_size]
            logger.info(f"Processing batch {i//batch_size + 1}/{(len(articles) + batch_size - 1)//batch_size}")
            
            # Process batch concurrently
            tasks = [self._analyze_single_article(article, min_relevance) for article in batch]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for result in results:
                if isinstance(result, dict):
                    relevant_articles.append(result)
            
            # Rate limiting between batches
            if i + batch_size < len(articles):
                await asyncio.sleep(2)
        
        relevance_rate = len(relevant_articles) / len(articles) * 100 if articles else 0
        logger.info(f"GPT analysis complete. {len(relevant_articles)} relevant articles found "
                   f"({relevance_rate:.1f}% relevance rate)")
        
        return relevant_articles
    
    async def _analyze_single_article(self, article: Dict, min_relevance: RelevanceLevel) -> Optional[Dict]:
        """Analyze single article with GPT"""
        try:
            analysis = await self.gpt_analyzer.analyze_article(
                title=article.get('title', ''),
                content=article.get('content', ''),
                url=article.get('url', '')
            )
            
            relevance_order = {
                RelevanceLevel.HIGH: 3,
                RelevanceLevel.MEDIUM: 2,
                RelevanceLevel.LOW: 1,
                RelevanceLevel.IRRELEVANT: 0
            }
            
            if relevance_order[analysis.relevance_level] >= relevance_order[min_relevance]:
                enhanced_article = article.copy()
                enhanced_article.update({
                    'relevance_level': analysis.relevance_level.value,
                    'risk_score': analysis.risk_score,
                    'entities': analysis.entities,
                    'risk_factors': analysis.risk_factors,
                    'risk_categories': analysis.risk_categories,
                    'timeline': analysis.timeline,
                    'gpt_summary': analysis.summary,
                    'confidence_score': analysis.confidence_score,
                    'analysis_timestamp': datetime.now().isoformat()
                })
                
                return enhanced_article
            
            return None
            
        except Exception as e:
            logger.error(f"Error analyzing article: {e}")
            return None

