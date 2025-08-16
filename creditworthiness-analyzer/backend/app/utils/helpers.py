# ================================================================
# FILE: backend/app/utils/helpers.py
# ================================================================
import re
import asyncio
import logging
from typing import List, Dict, Any, Callable, Optional, Union
from datetime import datetime, timezone
from urllib.parse import urlparse
from functools import wraps
import unicodedata

logger = logging.getLogger(__name__)

def clean_text(text: str) -> str:
    """Clean and normalize text content"""
    if not text:
        return ""
    
    # Normalize unicode characters
    text = unicodedata.normalize('NFKD', text)
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)]', '', text)
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text

def extract_domain(url: str) -> str:
    """Extract domain from URL"""
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        # Remove www. prefix
        if domain.startswith('www.'):
            domain = domain[4:]
        return domain
    except:
        return ""

def format_date(date_input: Union[str, datetime]) -> str:
    """Format date consistently"""
    try:
        if isinstance(date_input, str):
            # Try parsing common formats
            for fmt in ['%Y-%m-%d', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%dT%H:%M:%SZ', '%Y-%m-%dT%H:%M:%S.%fZ']:
                try:
                    dt = datetime.strptime(date_input, fmt)
                    break
                except ValueError:
                    continue
            else:
                return date_input  # Return original if parsing fails
        else:
            dt = date_input
        
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except:
        return str(date_input)

def calculate_relevance_score(entities: List[str], risk_factors: List[str], 
                            confidence: float) -> float:
    """Calculate overall relevance score based on extracted data"""
    # Base score from confidence
    score = confidence * 0.4
    
    # Entity score (more entities = higher relevance)
    entity_score = min(len(entities) * 0.1, 0.3)
    score += entity_score
    
    # Risk factor score (more risk factors = higher relevance)
    risk_score = min(len(risk_factors) * 0.05, 0.3)
    score += risk_score
    
    return min(score, 1.0)

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe storage"""
    # Remove or replace invalid characters
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Remove multiple consecutive underscores
    sanitized = re.sub(r'_+', '_', sanitized)
    
    # Remove leading/trailing dots and spaces
    sanitized = sanitized.strip('. ')
    
    # Ensure filename isn't too long
    if len(sanitized) > 255:
        name, ext = sanitized.rsplit('.', 1) if '.' in sanitized else (sanitized, '')
        max_name_len = 255 - len(ext) - 1 if ext else 255
        sanitized = name[:max_name_len] + ('.' + ext if ext else '')
    
    return sanitized or 'unnamed_file'

def retry_async(max_retries: int = 3, delay: float = 1.0, backoff: float = 2.0):
    """Async retry decorator"""
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            current_delay = delay
            last_exception = None
            
            for attempt in range(max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt == max_retries:
                        logger.error(f"Function {func.__name__} failed after {max_retries} retries: {e}")
                        raise e
                    
                    logger.warning(f"Function {func.__name__} failed on attempt {attempt + 1}: {e}")
                    await asyncio.sleep(current_delay)
                    current_delay *= backoff
            
            raise last_exception
        
        return wrapper
    return decorator

async def batch_process(items: List[Any], batch_size: int, 
                       processor: Callable, delay: float = 0.1) -> List[Any]:
    """Process items in batches asynchronously"""
    results = []
    
    for i in range(0, len(items), batch_size):
        batch = items[i:i + batch_size]
        batch_tasks = [processor(item) for item in batch]
        batch_results = await asyncio.gather(*batch_tasks, return_exceptions=True)
        
        # Filter out exceptions and log them
        for j, result in enumerate(batch_results):
            if isinstance(result, Exception):
                logger.error(f"Error processing item {i + j}: {result}")
            else:
                results.append(result)
        
        # Add delay between batches
        if delay > 0 and i + batch_size < len(items):
            await asyncio.sleep(delay)
    
    return results

