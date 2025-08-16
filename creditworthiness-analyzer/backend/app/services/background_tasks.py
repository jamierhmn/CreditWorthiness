# ================================================================
# FILE: backend/app/services/background_tasks.py
# ================================================================
import asyncio
import logging
from celery import Celery
from typing import Dict, Any
from datetime import datetime

from app.core.config import settings
from app.services.news_scraper import NewsAPIScraper
from app.services.weaviate_service import WeaviateService
from app.models.schemas import RelevanceLevel

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Celery
celery_app = Celery(
    "creditworthiness_tasks",
    broker=settings.REDIS_URL if hasattr(settings, 'REDIS_URL') else "redis://localhost:6379",
    backend=settings.REDIS_URL if hasattr(settings, 'REDIS_URL') else "redis://localhost:6379"
)

# Celery configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    result_expires=3600,  # 1 hour
    task_routes={
        'app.services.background_tasks.scraping_task': {'queue': 'scraping'},
        'app.services.background_tasks.analysis_task': {'queue': 'analysis'},
    },
    worker_prefetch_multiplier=1,
    task_acks_late=True,
)

# Task status storage (in production, use Redis or database)
task_status = {}

@celery_app.task(bind=True)
def scraping_task(self, days_back: int, articles_per_query: int, min_relevance: str):
    """
    Background task for comprehensive news scraping and analysis
    """
    task_id = self.request.id
    
    try:
        # Update task status
        task_status[task_id] = {
            "status": "started",
            "message": "Initializing scraping task...",
            "progress": {"articles_scraped": 0, "articles_analyzed": 0, "articles_stored": 0},
            "started_at": datetime.now().isoformat()
        }
        
        logger.info(f"Starting scraping task {task_id}")
        
        # Initialize services
        scraper = NewsAPIScraper()
        weaviate_service = WeaviateService()
        
        # Initialize Weaviate (synchronous call)
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            loop.run_until_complete(weaviate_service.initialize())
        except Exception as e:
            logger.error(f"Failed to initialize Weaviate: {e}")
            task_status[task_id] = {
                "status": "failed",
                "message": f"Failed to initialize Weaviate: {str(e)}",
                "progress": task_status[task_id]["progress"]
            }
            return task_status[task_id]
        
        # Step 1: Scrape articles
        task_status[task_id]["status"] = "scraping"
        task_status[task_id]["message"] = "Scraping news articles..."
        
        raw_articles = loop.run_until_complete(
            scraper.scrape_comprehensive_news(days_back, articles_per_query)
        )
        
        task_status[task_id]["progress"]["articles_scraped"] = len(raw_articles)
        logger.info(f"Scraped {len(raw_articles)} articles")
        
        if not raw_articles:
            task_status[task_id] = {
                "status": "completed",
                "message": "No articles found to process",
                "progress": task_status[task_id]["progress"]
            }
            return task_status[task_id]
        
        # Step 2: Analyze with GPT
        task_status[task_id]["status"] = "analyzing"
        task_status[task_id]["message"] = "Analyzing articles with GPT..."
        
        min_rel_enum = RelevanceLevel(min_relevance)
        relevant_articles = loop.run_until_complete(
            scraper.analyze_and_filter_articles(raw_articles, min_rel_enum)
        )
        
        task_status[task_id]["progress"]["articles_analyzed"] = len(relevant_articles)
        logger.info(f"Analyzed {len(relevant_articles)} relevant articles")
        
        # Step 3: Store in Weaviate
        task_status[task_id]["status"] = "storing"
        task_status[task_id]["message"] = "Storing articles in database..."
        
        if relevant_articles:
            success = loop.run_until_complete(
                weaviate_service.store_articles(relevant_articles)
            )
            
            if success:
                task_status[task_id]["progress"]["articles_stored"] = len(relevant_articles)
                task_status[task_id]["status"] = "completed"
                task_status[task_id]["message"] = f"Successfully processed {len(relevant_articles)} relevant articles"
                logger.info(f"Task {task_id} completed successfully")
            else:
                task_status[task_id]["status"] = "failed"
                task_status[task_id]["message"] = "Failed to store articles in database"
        else:
            task_status[task_id]["status"] = "completed"
            task_status[task_id]["message"] = "No relevant articles found to store"
        
        loop.close()
        return task_status[task_id]
        
    except Exception as e:
        logger.error(f"Scraping task {task_id} failed: {str(e)}")
        task_status[task_id] = {
            "status": "failed",
            "message": f"Task failed: {str(e)}",
            "progress": task_status.get(task_id, {}).get("progress", {})
        }
        return task_status[task_id]

def get_task_status(task_id: str) -> Dict[str, Any]:
    """
    Get the status of a background task
    """
    if task_id in task_status:
        return task_status[task_id]
    
    # Try to get status from Celery
    result = celery_app.AsyncResult(task_id)
    
    if result.state == 'PENDING':
        return {
            "status": "pending",
            "message": "Task is waiting to be processed",
            "progress": {}
        }
    elif result.state == 'PROGRESS':
        return {
            "status": "in_progress", 
            "message": result.info.get('message', 'Task is in progress'),
            "progress": result.info.get('progress', {})
        }
    elif result.state == 'SUCCESS':
        return {
            "status": "completed",
            "message": "Task completed successfully",
            "result": result.result
        }
    elif result.state == 'FAILURE':
        return {
            "status": "failed",
            "message": f"Task failed: {str(result.info)}",
            "progress": {}
        }
    else:
        return {
            "status": result.state.lower(),
            "message": f"Task state: {result.state}",
            "progress": {}
        }

