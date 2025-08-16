# ================================================================
# FILE: backend/app/services/gpt_analyzer.py
# ================================================================
import openai
import json
import re
from typing import Dict, List, Optional
from dataclasses import dataclass
import logging

from app.models.schemas import RelevanceLevel
from app.core.config import settings

logger = logging.getLogger(__name__)

@dataclass
class CreditworthinessAnalysis:
    relevance_level: RelevanceLevel
    risk_score: float
    entities: List[str]
    risk_factors: List[str]
    risk_categories: List[str]
    timeline: Optional[str]
    summary: str
    confidence_score: float

class GPTCreditworthinessAnalyzer:
    def __init__(self):
        if not settings.OPENAI_API_KEY:
            raise ValueError("OpenAI API key not configured")
        
        openai.api_key = settings.OPENAI_API_KEY
        self.model = settings.GPT_MODEL
        self.temperature = settings.GPT_TEMPERATURE
        self.max_tokens = settings.GPT_MAX_TOKENS
        
        self.risk_categories = [
            "Financial Performance", "Regulatory Risk", "Market Risk",
            "Operational Risk", "Credit Risk", "Liquidity Risk",
            "Reputation Risk", "Compliance Risk", "Sector Risk",
            "Geopolitical Risk", "ESG Risk", "Technology Risk"
        ]
    
    async def analyze_article(self, title: str, content: str, url: str = "") -> CreditworthinessAnalysis:
        """Analyze article for creditworthiness relevance"""
        try:
            prompt = self._create_analysis_prompt(title, content)
            
            response = await openai.ChatCompletion.acreate(
                model=self.model,
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            analysis_result = self._parse_gpt_response(response.choices[0].message.content)
            logger.info(f"Analyzed article: {title[:50]}... - Relevance: {analysis_result.relevance_level}")
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error analyzing article: {str(e)}")
            return CreditworthinessAnalysis(
                relevance_level=RelevanceLevel.IRRELEVANT,
                risk_score=0.0,
                entities=[],
                risk_factors=[],
                risk_categories=[],
                timeline=None,
                summary="Analysis failed",
                confidence_score=0.0
            )
    
    def _get_system_prompt(self) -> str:
        return """You are an expert financial analyst specializing in creditworthiness assessment. 
        Analyze news articles for their relevance to creditworthiness analysis.
        
        Relevant articles include:
        - Financial performance reports, earnings, revenue changes
        - Credit rating changes or reviews
        - Debt issuance, restructuring, or defaults
        - Regulatory actions affecting financial stability
        - Major business developments impacting credit risk
        - Liquidity events or cash flow issues
        - ESG factors affecting financial risk
        
        Respond in valid JSON format only."""
    
    def _create_analysis_prompt(self, title: str, content: str) -> str:
        # Truncate content if too long
        if len(content) > 3000:
            content = content[:3000] + "..."
        
        return f"""
        Analyze this article for creditworthiness relevance:
        
        TITLE: {title}
        CONTENT: {content}
        
        Provide analysis in this JSON format:
        {{
            "relevance_level": "HIGH|MEDIUM|LOW|IRRELEVANT",
            "risk_score": 0.0-1.0,
            "entities": ["company1", "company2"],
            "risk_factors": ["factor1", "factor2"],
            "risk_categories": ["{', '.join(self.risk_categories[:3])}"],
            "timeline": "immediate|short-term|medium-term|long-term|null",
            "summary": "Brief creditworthiness-focused summary",
            "confidence_score": 0.0-1.0
        }}
        
        Criteria:
        - HIGH: Direct creditworthiness impact
        - MEDIUM: Indirect financial impact
        - LOW: Potential future impact
        - IRRELEVANT: No creditworthiness relevance
        """
    
    def _parse_gpt_response(self, response_text: str) -> CreditworthinessAnalysis:
        try:
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if not json_match:
                raise ValueError("No JSON found in response")
            
            data = json.loads(json_match.group())
            
            return CreditworthinessAnalysis(
                relevance_level=RelevanceLevel(data.get("relevance_level", "IRRELEVANT")),
                risk_score=max(0.0, min(1.0, float(data.get("risk_score", 0.0)))),
                entities=data.get("entities", []),
                risk_factors=data.get("risk_factors", []),
                risk_categories=data.get("risk_categories", []),
                timeline=data.get("timeline"),
                summary=data.get("summary", ""),
                confidence_score=max(0.0, min(1.0, float(data.get("confidence_score", 0.5))))
            )
            
        except Exception as e:
            logger.error(f"Error parsing GPT response: {e}")
            return CreditworthinessAnalysis(
                relevance_level=RelevanceLevel.IRRELEVANT,
                risk_score=0.0,
                entities=[],
                risk_factors=[],
                risk_categories=[],
                timeline=None,
                summary="Parsing failed",
                confidence_score=0.0
            )

