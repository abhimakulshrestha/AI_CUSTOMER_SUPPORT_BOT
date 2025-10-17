# Goal: Implement AI-driven FAQ chatbot backend for simulated customer support.
# Cursor should maintain modular structure and Flask REST endpoints.

"""
Utility functions and constants for the AI Customer Support Bot.
"""

import uuid
from typing import Dict, Any
from datetime import datetime

# Configuration constants
DEFAULT_CONFIDENCE_THRESHOLD = 0.7
ESCALATION_CONFIDENCE_THRESHOLD = 0.4
MAX_SESSION_HISTORY = 10

def generate_session_id() -> str:
    """Generate a unique session ID for new conversations."""
    return str(uuid.uuid4())

def get_current_timestamp() -> str:
    """Get current timestamp in ISO format."""
    return datetime.now().isoformat()

def format_response(response_text: str, session_id: str, confidence: float = 1.0) -> Dict[str, Any]:
    """Format a standardized response object."""
    return {
        "response": response_text,
        "session_id": session_id,
        "confidence": confidence,
        "timestamp": get_current_timestamp()
    }

def should_escalate(confidence: float) -> bool:
    """Determine if a query should be escalated based on confidence score."""
    return confidence < ESCALATION_CONFIDENCE_THRESHOLD

def validate_session_id(session_id: str) -> bool:
    """Validate if session_id is a proper UUID format."""
    try:
        uuid.UUID(session_id)
        return True
    except ValueError:
        return False
