import re
from typing import List
import logging
from models.esg_analysis import GreenwashingIndicators

logger = logging.getLogger(__name__)


class GreenwashingDetector:
    """Detector for greenwashing indicators in ESG content"""
    
    # Vague claims without specifics
    VAGUE_CLAIMS = [
        r'\b(eco-friendly|green|natural|sustainable|environmentally friendly)\b(?!\s+(by|through|via|with|using))',
        r'\b(carbon neutral|net zero)\b(?!\s+(by \d{4}|through|via))',
        r'\bcommitted to\b(?!\s+\d)',
        r'\bworking towards\b(?!\s+\d)',
    ]
    
    # Exaggeration patterns
    EXAGGERATION_PATTERNS = [
        r'\b(100%|completely|totally|absolutely|perfectly)\s+(green|sustainable|eco-friendly|clean)',
        r'\b(world\'s (most|best|leading)|industry-leading)\b.*\b(sustainable|green|eco)\b',
        r'\b(revolutionary|groundbreaking|unprecedented)\b.*\b(environmental|sustainability)\b',
    ]
    
    # Lack of evidence indicators
    EVIDENCE_LACKING = [
        r'\b(believe|feel|think)\b.*\b(sustainable|environmental|green)\b',
        r'\b(plan to|intend to|hope to|aim to)\b(?!.*\bby \d{4}\b)',
        r'\b(exploring|considering|evaluating)\b.*\b(sustainability|environmental)\b',
    ]
    
    # Misleading language
    MISLEADING_TERMS = [
        r'\b(all-natural|pure|organic)\b(?!.*certified)',
        r'\b(chemical-free|toxin-free)\b',
        r'\b(offset|compensate)\b(?!.*\b(verified|certified|third-party)\b)',
    ]
    
    @staticmethod
    def detect(text: str) -> GreenwashingIndicators:
        """
        Detect greenwashing indicators in text
        
        Args:
            text: Input text to analyze
            
        Returns:
            GreenwashingIndicators object
        """
        try:
            text_lower = text.lower()
            indicators = []
            suspicious_claims = []
            
            # Check for vague claims
            for pattern in GreenwashingDetector.VAGUE_CLAIMS:
                matches = re.findall(pattern, text_lower, re.IGNORECASE)
                if matches:
                    indicators.append("Vague environmental claims without specific details")
                    suspicious_claims.extend([m if isinstance(m, str) else m[0] for m in matches[:3]])
            
            # Check for exaggerations
            for pattern in GreenwashingDetector.EXAGGERATION_PATTERNS:
                matches = re.findall(pattern, text_lower, re.IGNORECASE)
                if matches:
                    indicators.append("Exaggerated environmental claims")
                    suspicious_claims.extend([m if isinstance(m, str) else m[0] for m in matches[:3]])
            
            # Check for lack of evidence
            for pattern in GreenwashingDetector.EVIDENCE_LACKING:
                matches = re.findall(pattern, text_lower, re.IGNORECASE)
                if matches:
                    indicators.append("Claims lacking concrete evidence or timelines")
                    suspicious_claims.extend([m if isinstance(m, str) else m[0] for m in matches[:3]])
            
            # Check for misleading terms
            for pattern in GreenwashingDetector.MISLEADING_TERMS:
                matches = re.findall(pattern, text_lower, re.IGNORECASE)
                if matches:
                    indicators.append("Potentially misleading environmental terminology")
                    suspicious_claims.extend([m if isinstance(m, str) else m[0] for m in matches[:3]])
            
            # Calculate confidence score
            total_indicators = len(indicators)
            confidence = min(total_indicators * 0.25, 1.0)  # 0.25 per indicator type, max 1.0
            
            # Remove duplicates
            indicators = list(set(indicators))
            suspicious_claims = list(set(suspicious_claims))[:10]
            
            return GreenwashingIndicators(
                detected=total_indicators > 0,
                confidence=confidence,
                indicators=indicators,
                suspicious_claims=suspicious_claims
            )
            
        except Exception as e:
            logger.error(f"Error detecting greenwashing: {e}")
            return GreenwashingIndicators(detected=False, confidence=0.0)
    
    @staticmethod
    def get_severity(indicators: GreenwashingIndicators) -> str:
        """
        Get severity level of greenwashing
        
        Args:
            indicators: GreenwashingIndicators object
            
        Returns:
            Severity level: "none", "low", "medium", "high"
        """
        if not indicators.detected:
            return "none"
        
        if indicators.confidence < 0.3:
            return "low"
        elif indicators.confidence < 0.6:
            return "medium"
        else:
            return "high"
