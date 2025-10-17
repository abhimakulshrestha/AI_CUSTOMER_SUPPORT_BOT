# Goal: Implement AI-driven FAQ chatbot backend for simulated customer support.
# Cursor should maintain modular structure and Flask REST endpoints.

"""
FAQ Engine module for the AI Customer Support Bot.
Handles FAQ matching and retrieval using similarity search.
"""

import json
import os
import re
from typing import Dict, Any, List, Optional
from difflib import SequenceMatcher

class FAQEngine:
    """Handles FAQ matching and retrieval using similarity search."""
    
    def __init__(self, faq_file_path: str = "faq_data.json"):
        """Initialize FAQ engine with FAQ data file."""
        self.faq_file_path = faq_file_path
        self.faqs = self._load_faqs()
    
    def _load_faqs(self) -> List[Dict[str, Any]]:
        """Load FAQ data from JSON file."""
        try:
            with open(self.faq_file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                return data.get('faqs', [])
        except FileNotFoundError:
            print(f"Warning: FAQ file {self.faq_file_path} not found. Using empty FAQ list.")
            return []
        except json.JSONDecodeError as e:
            print(f"Error parsing FAQ file: {e}")
            return []
    
    def _normalize_text(self, text: str) -> str:
        """Normalize text for better matching."""
        # Convert to lowercase and remove extra whitespace
        text = re.sub(r'\s+', ' ', text.lower().strip())
        # Remove punctuation except for essential characters
        text = re.sub(r'[^\w\s]', ' ', text)
        return text
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two texts using SequenceMatcher."""
        return SequenceMatcher(None, text1, text2).ratio()
    
    def _keyword_match_score(self, query: str, keywords: List[str]) -> float:
        """Calculate keyword matching score."""
        query_words = set(self._normalize_text(query).split())
        keyword_words = set([self._normalize_text(kw) for kw in keywords])
        
        if not keyword_words:
            return 0.0
        
        # Calculate intersection ratio
        intersection = query_words.intersection(keyword_words)
        return len(intersection) / len(keyword_words)
    
    def _calculate_match_score(self, query: str, faq: Dict[str, Any]) -> float:
        """Calculate overall match score for a FAQ entry."""
        normalized_query = self._normalize_text(query)
        normalized_question = self._normalize_text(faq['question'])
        
        # Question similarity (weight: 0.6)
        question_similarity = self._calculate_similarity(normalized_query, normalized_question)
        
        # Keyword matching (weight: 0.4)
        keyword_score = self._keyword_match_score(query, faq.get('keywords', []))
        
        # Weighted combination
        total_score = (question_similarity * 0.6) + (keyword_score * 0.4)
        
        return total_score
    
    def get_response(self, query: str, threshold: float = 0.7) -> Dict[str, Any]:
        """
        Search FAQ data for a question similar to the query.
        
        Args:
            query: User's question
            threshold: Minimum confidence threshold for matching
            
        Returns:
            Dict with answer, confidence, and FAQ ID, or None if no match found
        """
        if not self.faqs:
            return {"answer": None, "confidence": 0.0, "faq_id": None}
        
        best_match = None
        best_score = 0.0
        
        # Find the best matching FAQ
        for faq in self.faqs:
            score = self._calculate_match_score(query, faq)
            if score > best_score:
                best_score = score
                best_match = faq
        
        # Check if the best match meets the threshold
        if best_match and best_score >= threshold:
            return {
                "answer": best_match["answer"],
                "confidence": best_score,
                "faq_id": best_match["id"],
                "question": best_match["question"]
            }
        else:
            return {"answer": None, "confidence": best_score, "faq_id": None}
    
    def get_all_faqs(self) -> List[Dict[str, Any]]:
        """Get all FAQ entries."""
        return self.faqs.copy()
    
    def add_faq(self, question: str, answer: str, keywords: List[str] = None) -> bool:
        """Add a new FAQ entry to the database."""
        try:
            if keywords is None:
                keywords = []
            
            # Generate new ID
            new_id = max([faq.get('id', 0) for faq in self.faqs], default=0) + 1
            
            new_faq = {
                "id": new_id,
                "question": question,
                "answer": answer,
                "keywords": keywords
            }
            
            self.faqs.append(new_faq)
            self._save_faqs()
            return True
        except Exception as e:
            print(f"Error adding FAQ: {e}")
            return False
    
    def _save_faqs(self) -> None:
        """Save FAQ data back to JSON file."""
        try:
            data = {"faqs": self.faqs}
            with open(self.faq_file_path, 'w', encoding='utf-8') as file:
                json.dump(data, file, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving FAQs: {e}")
    
    def search_faqs(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Search FAQs and return top matches with scores."""
        if not self.faqs:
            return []
        
        matches = []
        for faq in self.faqs:
            score = self._calculate_match_score(query, faq)
            if score > 0.1:  # Only include matches with some relevance
                matches.append({
                    "faq": faq,
                    "score": score
                })
        
        # Sort by score and return top matches
        matches.sort(key=lambda x: x["score"], reverse=True)
        return matches[:limit]
