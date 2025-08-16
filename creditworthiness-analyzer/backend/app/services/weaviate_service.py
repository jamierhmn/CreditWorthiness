# ================================================================
# FILE: backend/app/services/weaviate_service.py
# ================================================================
import weaviate
import logging
from typing import List, Dict, Optional, Any
from datetime import datetime

from app.core.config import settings

logger = logging.getLogger(__name__)

class WeaviateService:
    def __init__(self):
        self.client = None
        self.class_name = "CreditworthinessArticle"
    
    async def initialize(self):
        """Initialize Weaviate client and schema"""
        try:
            auth_config = None
            if settings.WEAVIATE_API_KEY:
                auth_config = weaviate.auth.AuthApiKey(api_key=settings.WEAVIATE_API_KEY)
            
            self.client = weaviate.Client(
                url=settings.WEAVIATE_URL,
                auth_client_secret=auth_config
            )
            
            # Test connection
            if self.client.is_ready():
                logger.info("Connected to Weaviate successfully")
                await self._create_schema()
            else:
                raise Exception("Weaviate is not ready")
                
        except Exception as e:
            logger.error(f"Failed to initialize Weaviate: {e}")
            raise
    
    async def _create_schema(self):
        """Create Weaviate schema"""
        schema = {
            "classes": [
                {
                    "class": self.class_name,
                    "description": "Financial news articles analyzed for creditworthiness relevance",
                    "vectorizer": "text2vec-openai",
                    "moduleConfig": {
                        "text2vec-openai": {
                            "model": "ada",
                            "modelVersion": "002",
                            "type": "text"
                        }
                    },
                    "properties": [
                        {"name": "title", "dataType": ["text"], "description": "Article title"},
                        {"name": "content", "dataType": ["text"], "description": "Article content"},
                        {"name": "url", "dataType": ["text"], "description": "Article URL"},
                        {"name": "source", "dataType": ["text"], "description": "News source"},
                        {"name": "published_at", "dataType": ["date"], "description": "Publication date"},
                        {"name": "relevance_level", "dataType": ["text"], "description": "Relevance level"},
                        {"name": "risk_score", "dataType": ["number"], "description": "Risk score 0-1"},
                        {"name": "entities", "dataType": ["text[]"], "description": "Extracted entities"},
                        {"name": "risk_factors", "dataType": ["text[]"], "description": "Risk factors"},
                        {"name": "risk_categories", "dataType": ["text[]"], "description": "Risk categories"},
                        {"name": "timeline", "dataType": ["text"], "description": "Risk timeline"},
                        {"name": "gpt_summary", "dataType": ["text"], "description": "GPT summary"},
                        {"name": "confidence_score", "dataType": ["number"], "description": "Confidence score"},
                        {"name": "analysis_timestamp", "dataType": ["date"], "description": "Analysis timestamp"}
                    ]
                }
            ]
        }
        
        try:
            if not self.client.schema.exists(self.class_name):
                self.client.schema.create(schema)
                logger.info("Weaviate schema created successfully")
            else:
                logger.info("Weaviate schema already exists")
        except Exception as e:
            logger.error(f"Error creating schema: {e}")
            raise
    
    async def store_articles(self, articles: List[Dict]) -> bool:
        """Store articles in Weaviate"""
        try:
            batch_size = 100
            with self.client.batch(batch_size=batch_size, dynamic=True) as batch:
                for article in articles:
                    # Prepare properties
                    properties = {
                        "title": article.get("title", ""),
                        "content": article.get("content", ""),
                        "url": article.get("url", ""),
                        "source": article.get("source", ""),
                        "published_at": article.get("published_at", ""),
                        "relevance_level": article.get("relevance_level", ""),
                        "risk_score": article.get("risk_score", 0.0),
                        "entities": article.get("entities", []),
                        "risk_factors": article.get("risk_factors", []),
                        "risk_categories": article.get("risk_categories", []),
                        "timeline": article.get("timeline", ""),
                        "gpt_summary": article.get("gpt_summary", ""),
                        "confidence_score": article.get("confidence_score", 0.0),
                        "analysis_timestamp": article.get("analysis_timestamp", datetime.now().isoformat())
                    }
                    
                    batch.add_data_object(
                        data_object=properties,
                        class_name=self.class_name
                    )
            
            logger.info(f"Stored {len(articles)} articles in Weaviate")
            return True
            
        except Exception as e:
            logger.error(f"Error storing articles: {e}")
            return False
    
    async def search_articles(self, query: str, limit: int = 10, filters: Dict = None) -> List[Dict]:
        """Search articles in Weaviate"""
        try:
            search_query = (
                self.client.query
                .get(self.class_name, [
                    "title", "content", "url", "source", "published_at",
                    "relevance_level", "risk_score", "entities", "risk_factors",
                    "risk_categories", "timeline", "gpt_summary", "confidence_score"
                ])
                .with_near_text({"concepts": [query]})
                .with_limit(limit)
            )
            
            # Add filters if provided
            if filters:
                where_filter = self._build_where_filter(filters)
                if where_filter:
                    search_query = search_query.with_where(where_filter)
            
            result = search_query.do()
            
            articles = []
            if "data" in result and "Get" in result["data"]:
                articles = result["data"]["Get"][self.class_name]
            
            logger.info(f"Found {len(articles)} articles for query: {query}")
            return articles
            
        except Exception as e:
            logger.error(f"Error searching articles: {e}")
            return []
    
    def _build_where_filter(self, filters: Dict) -> Optional[Dict]:
        """Build Weaviate where filter from filters dict"""
        conditions = []
        
        if filters.get("min_relevance"):
            relevance_map = {"HIGH": 3, "MEDIUM": 2, "LOW": 1}
            min_val = relevance_map.get(filters["min_relevance"], 1)
            
            relevance_conditions = []
            for level, val in relevance_map.items():
                if val >= min_val:
                    relevance_conditions.append({
                        "path": ["relevance_level"],
                        "operator": "Equal",
                        "valueText": level
                    })
            
            if len(relevance_conditions) > 1:
                conditions.append({
                    "operator": "Or",
                    "operands": relevance_conditions
                })
            elif relevance_conditions:
                conditions.append(relevance_conditions[0])
        
        if filters.get("risk_score_range"):
            min_risk, max_risk = filters["risk_score_range"]
            conditions.extend([
                {
                    "path": ["risk_score"],
                    "operator": "GreaterThanEqual",
                    "valueNumber": min_risk
                },
                {
                    "path": ["risk_score"],
                    "operator": "LessThanEqual",
                    "valueNumber": max_risk
                }
            ])
        
        if filters.get("entities"):
            entity_conditions = []
            for entity in filters["entities"]:
                entity_conditions.append({
                    "path": ["entities"],
                    "operator": "ContainsAny",
                    "valueText": [entity]
                })
            
            if entity_conditions:
                if len(entity_conditions) > 1:
                    conditions.append({
                        "operator": "Or",
                        "operands": entity_conditions
                    })
                else:
                    conditions.append(entity_conditions[0])
        
        if not conditions:
            return None
        
        if len(conditions) == 1:
            return conditions[0]
        
        return {
            "operator": "And",
            "operands": conditions
        }

