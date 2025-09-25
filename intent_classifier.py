import re
from typing import Dict, List, Optional
import os
from google import genai
from google.genai import types
import json

class IntentClassifier:
    def __init__(self):
        """Initialize intent classifier with Gemini"""
        # IMPORTANT: Using Gemini integration from blueprint:python_gemini
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        self.gemini_client = genai.Client(api_key=api_key)
        
        # Define keywords for each category
        self.nec_keywords = [
            "nec", "national electrical code", "electrical code", "grounding", "bonding",
            "wiring", "circuit", "breaker", "panel", "conduit", "wire gauge", "ampacity",
            "voltage", "electrical installation", "electrical safety", "code requirement",
            "article", "section", "nfpa", "electrical standard"
        ]
        
        self.wattmonk_keywords = [
            "wattmonk", "solar design", "permit", "engineering review", "site survey",
            "proposal", "pto", "interconnection", "zippy", "plan set", "solar engineering",
            "solar installation", "structural review", "electrical review", "ahj",
            "utility", "solar professional", "solar installer"
        ]
    
    def classify_intent(self, query: str) -> Dict:
        """
        Classify user query intent
        
        Args:
            query: User query text
            
        Returns:
            Dictionary with intent classification results
        """
        query_lower = query.lower()
        
        # First, try keyword-based classification
        nec_score = self._calculate_keyword_score(query_lower, self.nec_keywords)
        wattmonk_score = self._calculate_keyword_score(query_lower, self.wattmonk_keywords)
        
        # If keyword scores are low, use LLM classification
        if max(nec_score, wattmonk_score) < 0.3:
            return self._llm_classify(query)
        
        # Determine intent based on keyword scores
        if nec_score > wattmonk_score and nec_score > 0.3:
            intent = "NEC"
            confidence = min(nec_score, 0.9)
        elif wattmonk_score > nec_score and wattmonk_score > 0.3:
            intent = "Wattmonk"
            confidence = min(wattmonk_score, 0.9)
        else:
            intent = "General"
            confidence = 0.5
        
        return {
            "intent": intent,
            "confidence": confidence,
            "nec_score": nec_score,
            "wattmonk_score": wattmonk_score
        }
    
    def _calculate_keyword_score(self, query: str, keywords: List[str]) -> float:
        """
        Calculate keyword matching score
        
        Args:
            query: Query text (lowercase)
            keywords: List of keywords to match
            
        Returns:
            Score between 0 and 1
        """
        matches = 0
        total_keywords = len(keywords)
        
        for keyword in keywords:
            if keyword in query:
                matches += 1
        
        return matches / total_keywords if total_keywords > 0 else 0
    
    def _llm_classify(self, query: str) -> Dict:
        """
        Use LLM for intent classification when keywords are insufficient
        
        Args:
            query: User query text
            
        Returns:
            Classification results
        """
        try:
            prompt = f"""
            Classify the following user query into one of these categories:
            1. NEC - Questions about National Electrical Code, electrical codes, wiring, circuits, grounding, electrical safety standards
            2. Wattmonk - Questions about Wattmonk company, solar engineering services, permit plans, site surveys, solar design
            3. General - General questions about electricity, solar power, or other topics not specifically about NEC codes or Wattmonk services
            
            Query: "{query}"
            
            Respond with JSON in this exact format:
            {{"intent": "NEC|Wattmonk|General", "confidence": 0.0-1.0, "reasoning": "brief explanation"}}
            """
            
            # Using newest Gemini model from blueprint:python_gemini
            # The newest Gemini model series is "gemini-2.5-flash" or "gemini-2.5-pro"
            response = self.gemini_client.models.generate_content(
                model="gemini-2.5-pro",
                contents=[
                    types.Content(role="user", parts=[types.Part(text=prompt)])
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )
            
            content = response.text
            if content is None:
                raise ValueError("Empty response from model")
            result = json.loads(content)
            
            return {
                "intent": result.get("intent", "General"),
                "confidence": float(result.get("confidence", 0.5)),
                "reasoning": result.get("reasoning", ""),
                "nec_score": 0.0,
                "wattmonk_score": 0.0
            }
            
        except Exception as e:
            print(f"Error in LLM classification: {str(e)}")
            return {
                "intent": "General",
                "confidence": 0.5,
                "reasoning": "Classification error, defaulting to general",
                "nec_score": 0.0,
                "wattmonk_score": 0.0
            }
    
    def get_search_filter(self, intent: str) -> Optional[str]:
        """
        Get search filter based on intent
        
        Args:
            intent: Classified intent
            
        Returns:
            Source filter for vector search
        """
        if intent == "NEC":
            return "NEC"
        elif intent == "Wattmonk":
            return "Wattmonk"
        else:
            return None  # No filter for general queries
