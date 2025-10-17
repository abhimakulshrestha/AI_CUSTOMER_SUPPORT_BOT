# Goal: Implement AI-driven FAQ chatbot backend for simulated customer support.
# Cursor should maintain modular structure and Flask REST endpoints.

"""
AI Engine module for the AI Customer Support Bot.
Generates context-aware responses using OpenAI API or rule-based fallback.
"""

import os
import random
from typing import Dict, Any, List, Optional
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class AIEngine:
    """Handles AI-powered response generation with fallback mechanisms."""
    
    def __init__(self):
        """Initialize AI engine with OpenAI client."""
        self.openai_client = None
        self.api_key = os.getenv('OPENAI_API_KEY')
        
        if self.api_key:
            try:
                self.openai_client = OpenAI(api_key=self.api_key)
                print("OpenAI client initialized successfully")
            except Exception as e:
                print(f"Failed to initialize OpenAI client: {e}")
                self.openai_client = None
        else:
            print("No OpenAI API key found. Using fallback responses only.")
    
    def generate_response(self, session_history: List[Dict[str, Any]], query: str) -> Dict[str, Any]:
        """
        Generate a context-aware response using AI or rule-based fallback.
        
        Args:
            session_history: List of previous messages in the conversation
            query: Current user query
            
        Returns:
            Dict with text, confidence, and source information
        """
        # Try OpenAI first if available
        if self.openai_client:
            try:
                ai_response = self._generate_openai_response(session_history, query)
                if ai_response["confidence"] > 0.3:  # Only use if confidence is reasonable
                    return ai_response
            except Exception as e:
                print(f"OpenAI API error: {e}")
        
        # Fallback to rule-based response
        return self._generate_fallback_response(session_history, query)
    
    def _generate_openai_response(self, session_history: List[Dict[str, Any]], query: str) -> Dict[str, Any]:
        """Generate response using OpenAI GPT API."""
        try:
            # Build conversation context
            messages = [
                {
                    "role": "system",
                    "content": """You are a helpful customer support assistant. Provide accurate, 
                    concise, and friendly responses. If you're unsure about something, 
                    acknowledge it and suggest contacting human support. Keep responses 
                    professional and helpful."""
                }
            ]
            
            # Add conversation history (last 5 messages to stay within token limits)
            recent_history = session_history[-5:] if len(session_history) > 5 else session_history
            for msg in recent_history:
                messages.append({
                    "role": msg["role"],
                    "content": msg["message"]
                })
            
            # Add current query
            messages.append({
                "role": "user",
                "content": query
            })
            
            # Make API call
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=200,
                temperature=0.7
            )
            
            response_text = response.choices[0].message.content.strip()
            
            # Calculate confidence based on response characteristics
            confidence = self._calculate_confidence(response_text, query)
            
            return {
                "text": response_text,
                "confidence": confidence,
                "source": "openai"
            }
            
        except Exception as e:
            print(f"Error generating OpenAI response: {e}")
            return {
                "text": "I'm having trouble processing your request right now.",
                "confidence": 0.1,
                "source": "error"
            }
    
    def _generate_fallback_response(self, session_history: List[Dict[str, Any]], query: str) -> Dict[str, Any]:
        """Generate fallback response using rule-based logic."""
        query_lower = query.lower()
        
        # Greeting responses
        if any(word in query_lower for word in ["hello", "hi", "hey", "good morning", "good afternoon"]):
            return {
                "text": "Hello! I'm here to help you with any questions or issues you might have. How can I assist you today?",
                "confidence": 0.8,
                "source": "fallback"
            }
        
        # Thank you responses
        if any(word in query_lower for word in ["thank", "thanks", "appreciate"]):
            return {
                "text": "You're very welcome! I'm glad I could help. Is there anything else you need assistance with?",
                "confidence": 0.8,
                "source": "fallback"
            }
        
        # Goodbye responses
        if any(word in query_lower for word in ["bye", "goodbye", "see you", "farewell"]):
            return {
                "text": "Goodbye! Thank you for contacting us. Have a great day!",
                "confidence": 0.8,
                "source": "fallback"
            }
        
        # Problem/issue responses
        if any(word in query_lower for word in ["problem", "issue", "error", "bug", "broken", "not working"]):
            return {
                "text": "I understand you're experiencing an issue. Let me help you troubleshoot this. Can you provide more details about what's happening?",
                "confidence": 0.6,
                "source": "fallback"
            }
        
        # Help requests
        if any(word in query_lower for word in ["help", "assist", "support", "how to"]):
            return {
                "text": "I'd be happy to help! Could you please provide more specific details about what you need assistance with?",
                "confidence": 0.6,
                "source": "fallback"
            }
        
        # Default response
        fallback_responses = [
            "I understand your question. Let me connect you with a human support agent who can provide more specific assistance.",
            "That's a great question. I'd recommend reaching out to our support team for detailed assistance with this matter.",
            "I want to make sure you get the most accurate information. Let me escalate this to our support team.",
            "This requires more detailed assistance. I'll connect you with a specialist who can help you better."
        ]
        
        return {
            "text": random.choice(fallback_responses),
            "confidence": 0.3,
            "source": "fallback"
        }
    
    def _calculate_confidence(self, response_text: str, query: str) -> float:
        """Calculate confidence score for AI-generated response."""
        confidence = 0.5  # Base confidence
        
        # Increase confidence for longer, more detailed responses
        if len(response_text) > 50:
            confidence += 0.1
        
        # Decrease confidence for uncertain language
        uncertain_phrases = ["i'm not sure", "i don't know", "maybe", "perhaps", "might be"]
        if any(phrase in response_text.lower() for phrase in uncertain_phrases):
            confidence -= 0.2
        
        # Increase confidence for helpful action words
        helpful_phrases = ["here's how", "you can", "follow these steps", "to resolve this"]
        if any(phrase in response_text.lower() for phrase in helpful_phrases):
            confidence += 0.1
        
        # Ensure confidence is within bounds
        return max(0.1, min(0.9, confidence))
    
    def is_available(self) -> bool:
        """Check if OpenAI API is available."""
        return self.openai_client is not None
    
    def get_engine_status(self) -> Dict[str, Any]:
        """Get current status of the AI engine."""
        return {
            "openai_available": self.is_available(),
            "api_key_configured": bool(self.api_key),
            "engine_type": "openai" if self.is_available() else "fallback"
        }
