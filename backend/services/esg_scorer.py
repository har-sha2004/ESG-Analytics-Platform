from typing import Dict, List, Tuple
import logging
from models.esg_analysis import ESGAnalysis, TopicClassification, SentimentAnalysis
from models.esg_score import ESGScoreBreakdown, ESGScoreExplanation
from config import settings

logger = logging.getLogger(__name__)


class ESGScorer:
    """Service for calculating ESG scores from analysis results"""
    
    @staticmethod
    def calculate_scores(analyses: List[ESGAnalysis]) -> Tuple[ESGScoreBreakdown, ESGScoreExplanation, float]:
        """
        Calculate ESG scores from multiple analyses
        
        Args:
            analyses: List of ESGAnalysis objects
            
        Returns:
            Tuple of (ESGScoreBreakdown, ESGScoreExplanation, confidence_score)
        """
        if not analyses:
            return (
                ESGScoreBreakdown(environmental=50, social=50, governance=50, overall=50),
                ESGScoreExplanation(),
                0.0
            )
        
        try:
            # Aggregate topic scores
            env_scores = []
            social_scores = []
            gov_scores = []
            
            # Aggregate sentiment scores
            sentiments = []
            
            # Collect indicators
            positive_indicators = []
            negative_indicators = []
            risk_alerts = []
            key_factors = []
            
            for analysis in analyses:
                # Topic relevance scores (0-1)
                env_scores.append(analysis.topics.environmental)
                social_scores.append(analysis.topics.social)
                gov_scores.append(analysis.topics.governance)
                
                # Sentiment scores
                sentiments.append(analysis.sentiment)
                
                # Greenwashing detection
                if analysis.greenwashing.detected:
                    risk_alerts.append(f"Greenwashing indicators detected (confidence: {analysis.greenwashing.confidence:.2f})")
                    negative_indicators.extend(analysis.greenwashing.indicators[:2])
                
                # Key phrases as factors
                key_factors.extend(analysis.key_phrases[:3])
            
            # Calculate base scores from topic relevance
            avg_env_relevance = sum(env_scores) / len(env_scores)
            avg_social_relevance = sum(social_scores) / len(social_scores)
            avg_gov_relevance = sum(gov_scores) / len(gov_scores)
            
            # Calculate sentiment adjustment
            sentiment_adjustment = ESGScorer._calculate_sentiment_adjustment(sentiments)
            
            # Base scores (0-100) from relevance
            env_base = avg_env_relevance * 100
            social_base = avg_social_relevance * 100
            gov_base = avg_gov_relevance * 100
            
            # Apply sentiment adjustment
            env_score = max(0, min(100, env_base + sentiment_adjustment))
            social_score = max(0, min(100, social_base + sentiment_adjustment))
            gov_score = max(0, min(100, gov_base + sentiment_adjustment))
            
            # Calculate overall score with weights
            overall_score = (
                env_score * settings.ESG_WEIGHT_ENVIRONMENTAL +
                social_score * settings.ESG_WEIGHT_SOCIAL +
                gov_score * settings.ESG_WEIGHT_GOVERNANCE
            )
            
            # Build explanation
            if sentiment_adjustment > 0:
                positive_indicators.append(f"Positive sentiment in ESG content (+{sentiment_adjustment:.1f} points)")
            elif sentiment_adjustment < 0:
                negative_indicators.append(f"Negative sentiment in ESG content ({sentiment_adjustment:.1f} points)")
            
            # Add topic-based indicators
            if avg_env_relevance > 0.6:
                positive_indicators.append("Strong environmental focus in disclosures")
            if avg_social_relevance > 0.6:
                positive_indicators.append("Strong social responsibility emphasis")
            if avg_gov_relevance > 0.6:
                positive_indicators.append("Strong governance practices highlighted")
            
            # Calculate confidence based on data availability
            confidence = min(len(analyses) / 10.0, 1.0)  # More analyses = higher confidence
            
            # Remove duplicates and limit
            key_factors = list(set(key_factors))[:10]
            positive_indicators = list(set(positive_indicators))[:10]
            negative_indicators = list(set(negative_indicators))[:10]
            risk_alerts = list(set(risk_alerts))[:5]
            
            scores = ESGScoreBreakdown(
                environmental=round(env_score, 2),
                social=round(social_score, 2),
                governance=round(gov_score, 2),
                overall=round(overall_score, 2)
            )
            
            explanation = ESGScoreExplanation(
                key_factors=key_factors,
                positive_indicators=positive_indicators,
                negative_indicators=negative_indicators,
                risk_alerts=risk_alerts
            )
            
            return scores, explanation, confidence
            
        except Exception as e:
            logger.error(f"Error calculating ESG scores: {e}")
            return (
                ESGScoreBreakdown(environmental=50, social=50, governance=50, overall=50),
                ESGScoreExplanation(),
                0.0
            )
    
    @staticmethod
    def _calculate_sentiment_adjustment(sentiments: List[SentimentAnalysis]) -> float:
        """
        Calculate score adjustment based on sentiment
        
        Args:
            sentiments: List of SentimentAnalysis objects
            
        Returns:
            Adjustment value (-20 to +20)
        """
        if not sentiments:
            return 0.0
        
        positive_count = sum(1 for s in sentiments if s.label == "positive")
        negative_count = sum(1 for s in sentiments if s.label == "negative")
        total = len(sentiments)
        
        positive_ratio = positive_count / total
        negative_ratio = negative_count / total
        
        # Adjustment range: -20 to +20
        if positive_ratio > 0.6:
            return 20 * (positive_ratio - 0.5)
        elif negative_ratio > 0.6:
            return -20 * (negative_ratio - 0.5)
        else:
            return 0.0
    
    @staticmethod
    def categorize_score(score: float) -> str:
        """
        Categorize ESG score into rating
        
        Args:
            score: ESG score (0-100)
            
        Returns:
            Rating category
        """
        if score >= 80:
            return "Excellent"
        elif score >= 65:
            return "Good"
        elif score >= 50:
            return "Average"
        elif score >= 35:
            return "Below Average"
        else:
            return "Poor"
