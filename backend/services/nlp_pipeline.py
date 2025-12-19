import spacy
from transformers import pipeline
import re
from typing import List, Dict, Tuple
import logging
from models.esg_analysis import Entity, TopicClassification, SentimentAnalysis
from config import settings

logger = logging.getLogger(__name__)


class NLPPipeline:
    """NLP Pipeline for ESG text analysis"""
    
    def __init__(self):
        self.nlp = None
        self.sentiment_analyzer = None
        self.zero_shot_classifier = None
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize NLP models"""
        try:
            # Load spaCy model for NER
            logger.info(f"Loading spaCy model: {settings.SPACY_MODEL}")
            self.nlp = spacy.load(settings.SPACY_MODEL)
            
            # Load sentiment analysis model
            logger.info(f"Loading sentiment model: {settings.SENTIMENT_MODEL}")
            self.sentiment_analyzer = pipeline(
                "sentiment-analysis",
                model=settings.SENTIMENT_MODEL
            )
            
            # Load zero-shot classification for topic modeling
            logger.info("Loading zero-shot classifier")
            self.zero_shot_classifier = pipeline(
                "zero-shot-classification",
                model="facebook/bart-large-mnli"
            )
            
            logger.info("NLP models loaded successfully")
            
        except Exception as e:
            logger.error(f"Error initializing NLP models: {e}")
            raise
    
    def extract_entities(self, text: str) -> List[Entity]:
        """
        Extract named entities from text
        
        Args:
            text: Input text
            
        Returns:
            List of Entity objects
        """
        if not self.nlp:
            return []
        
        try:
            doc = self.nlp(text[:1000000])  # Limit text length
            entities = []
            
            for ent in doc.ents:
                entities.append(Entity(
                    text=ent.text,
                    label=ent.label_,
                    start=ent.start_char,
                    end=ent.end_char
                ))
            
            return entities
            
        except Exception as e:
            logger.error(f"Error extracting entities: {e}")
            return []
    
    def classify_topics(self, text: str) -> TopicClassification:
        """
        Classify text into ESG topics using zero-shot classification
        
        Args:
            text: Input text
            
        Returns:
            TopicClassification object
        """
        if not self.zero_shot_classifier:
            return TopicClassification()
        
        try:
            # Use first 1000 characters for classification
            sample_text = text[:1000]
            
            candidate_labels = [
                "environmental sustainability climate change emissions",
                "social responsibility labor rights diversity inclusion",
                "corporate governance ethics compliance transparency"
            ]
            
            result = self.zero_shot_classifier(
                sample_text,
                candidate_labels=candidate_labels,
                multi_label=True
            )
            
            # Map results to ESG categories
            classification = TopicClassification(
                environmental=result['scores'][0],
                social=result['scores'][1],
                governance=result['scores'][2]
            )
            
            # Determine primary topic
            max_score = max(result['scores'])
            if max_score == result['scores'][0]:
                classification.primary_topic = "environmental"
            elif max_score == result['scores'][1]:
                classification.primary_topic = "social"
            else:
                classification.primary_topic = "governance"
            
            return classification
            
        except Exception as e:
            logger.error(f"Error classifying topics: {e}")
            return TopicClassification()
    
    def analyze_sentiment(self, text: str) -> SentimentAnalysis:
        """
        Analyze sentiment of text
        
        Args:
            text: Input text
            
        Returns:
            SentimentAnalysis object
        """
        if not self.sentiment_analyzer:
            return SentimentAnalysis(label="neutral", score=0.5, confidence=0.0)
        
        try:
            # Use first 512 tokens for sentiment analysis
            sample_text = text[:512]
            
            result = self.sentiment_analyzer(sample_text)[0]
            
            # Map labels
            label_map = {
                "POSITIVE": "positive",
                "NEGATIVE": "negative",
                "NEUTRAL": "neutral"
            }
            
            label = label_map.get(result['label'].upper(), "neutral")
            
            return SentimentAnalysis(
                label=label,
                score=result['score'] if label == "positive" else 1 - result['score'],
                confidence=result['score']
            )
            
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
            return SentimentAnalysis(label="neutral", score=0.5, confidence=0.0)
    
    def extract_esg_keywords(self, text: str) -> Dict[str, List[str]]:
        """
        Extract ESG-related keywords from text
        
        Args:
            text: Input text
            
        Returns:
            Dictionary with ESG categories and keywords
        """
        # Define ESG keyword patterns
        esg_patterns = {
            "environmental": [
                r'\b(carbon|emission|climate|renewable|sustainability|pollution|waste|energy|water|biodiversity)\b',
                r'\b(greenhouse gas|ghg|co2|environmental impact|clean energy|solar|wind)\b'
            ],
            "social": [
                r'\b(diversity|inclusion|labor|employee|human rights|community|safety|health)\b',
                r'\b(workplace|training|benefits|equality|discrimination|harassment)\b'
            ],
            "governance": [
                r'\b(board|director|ethics|compliance|transparency|accountability|audit|risk)\b',
                r'\b(governance|shareholder|stakeholder|disclosure|regulation|policy)\b'
            ]
        }
        
        keywords = {
            "environmental": [],
            "social": [],
            "governance": []
        }
        
        text_lower = text.lower()
        
        for category, patterns in esg_patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, text_lower, re.IGNORECASE)
                keywords[category].extend(matches)
        
        # Remove duplicates and limit
        for category in keywords:
            keywords[category] = list(set(keywords[category]))[:20]
        
        return keywords
    
    def extract_key_phrases(self, text: str, max_phrases: int = 10) -> List[str]:
        """
        Extract key phrases from text using noun chunks
        
        Args:
            text: Input text
            max_phrases: Maximum number of phrases to return
            
        Returns:
            List of key phrases
        """
        if not self.nlp:
            return []
        
        try:
            doc = self.nlp(text[:100000])
            
            # Extract noun chunks as key phrases
            phrases = []
            for chunk in doc.noun_chunks:
                if len(chunk.text.split()) >= 2:  # At least 2 words
                    phrases.append(chunk.text)
            
            # Remove duplicates and limit
            phrases = list(set(phrases))[:max_phrases]
            
            return phrases
            
        except Exception as e:
            logger.error(f"Error extracting key phrases: {e}")
            return []


# Global instance
nlp_pipeline = None


def get_nlp_pipeline() -> NLPPipeline:
    """Get or create NLP pipeline instance"""
    global nlp_pipeline
    if nlp_pipeline is None:
        nlp_pipeline = NLPPipeline()
    return nlp_pipeline
