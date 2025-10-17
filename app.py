# Goal: Implement AI-driven FAQ chatbot backend for simulated customer support.
# Cursor should maintain modular structure and Flask REST endpoints.

"""
Main Flask application for the AI Customer Support Bot.
Provides REST API endpoints for chat functionality, FAQ management, and analytics.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from typing import Dict, Any

# Import our custom modules
from ai_engine import AIEngine
from faq_engine import FAQEngine
from db_manager import DatabaseManager
from utils import (
    generate_session_id, 
    format_response, 
    should_escalate, 
    validate_session_id,
    DEFAULT_CONFIDENCE_THRESHOLD,
    ESCALATION_CONFIDENCE_THRESHOLD
)

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend integration

# Initialize components
ai_engine = AIEngine()
faq_engine = FAQEngine()
db_manager = DatabaseManager()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "ai_engine": ai_engine.get_engine_status(),
        "faq_count": len(faq_engine.get_all_faqs()),
        "database_stats": db_manager.get_session_stats()
    })

@app.route('/chat', methods=['POST'])
def chat():
    """
    Main chat endpoint for handling user queries.
    
    Expected JSON payload:
    {
        "message": "user's question",
        "session_id": "optional session ID"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({"error": "Message is required"}), 400
        
        user_message = data['message'].strip()
        session_id = data.get('session_id')
        
        # Validate or generate session ID
        if not session_id or not validate_session_id(session_id):
            session_id = generate_session_id()
        
        # Save user message to database
        db_manager.save_message(session_id, "user", user_message)
        
        # Get conversation history
        conversation_history = db_manager.get_conversation(session_id)
        
        # Try FAQ engine first
        faq_response = faq_engine.get_response(user_message, DEFAULT_CONFIDENCE_THRESHOLD)
        
        if faq_response["answer"]:
            # FAQ match found
            response_text = faq_response["answer"]
            confidence = faq_response["confidence"]
            source = "faq"
        else:
            # Use AI engine for response
            ai_response = ai_engine.generate_response(conversation_history, user_message)
            response_text = ai_response["text"]
            confidence = ai_response["confidence"]
            source = ai_response["source"]
        
        # Check if escalation is needed
        if should_escalate(confidence):
            escalation_reason = f"Low confidence response (confidence: {confidence:.2f})"
            db_manager.log_escalation(session_id, user_message, escalation_reason)
            response_text += "\n\nI'm connecting you with a human support agent for better assistance."
        
        # Save bot response to database
        db_manager.save_message(session_id, "assistant", response_text)
        
        # Format and return response
        response = format_response(response_text, session_id, confidence)
        response["source"] = source
        response["escalated"] = should_escalate(confidence)
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route('/chat/history/<session_id>', methods=['GET'])
def get_chat_history(session_id: str):
    """Get chat history for a specific session."""
    try:
        if not validate_session_id(session_id):
            return jsonify({"error": "Invalid session ID"}), 400
        
        history = db_manager.get_conversation(session_id)
        return jsonify({
            "session_id": session_id,
            "messages": history
        })
        
    except Exception as e:
        return jsonify({"error": f"Error retrieving chat history: {str(e)}"}), 500

@app.route('/faqs', methods=['GET'])
def get_faqs():
    """Get all FAQ entries."""
    try:
        faqs = faq_engine.get_all_faqs()
        return jsonify({"faqs": faqs})
        
    except Exception as e:
        return jsonify({"error": f"Error retrieving FAQs: {str(e)}"}), 500

@app.route('/faqs/search', methods=['POST'])
def search_faqs():
    """
    Search FAQs based on query.
    
    Expected JSON payload:
    {
        "query": "search query",
        "limit": 5 (optional)
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({"error": "Query is required"}), 400
        
        query = data['query'].strip()
        limit = data.get('limit', 5)
        
        results = faq_engine.search_faqs(query, limit)
        return jsonify({
            "query": query,
            "results": results
        })
        
    except Exception as e:
        return jsonify({"error": f"Error searching FAQs: {str(e)}"}), 500

@app.route('/faqs', methods=['POST'])
def add_faq():
    """
    Add a new FAQ entry.
    
    Expected JSON payload:
    {
        "question": "FAQ question",
        "answer": "FAQ answer",
        "keywords": ["keyword1", "keyword2"] (optional)
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'question' not in data or 'answer' not in data:
            return jsonify({"error": "Question and answer are required"}), 400
        
        question = data['question'].strip()
        answer = data['answer'].strip()
        keywords = data.get('keywords', [])
        
        success = faq_engine.add_faq(question, answer, keywords)
        
        if success:
            return jsonify({"message": "FAQ added successfully"}), 201
        else:
            return jsonify({"error": "Failed to add FAQ"}), 500
            
    except Exception as e:
        return jsonify({"error": f"Error adding FAQ: {str(e)}"}), 500

@app.route('/escalations', methods=['GET'])
def get_escalations():
    """Get recent escalations."""
    try:
        limit = request.args.get('limit', 100, type=int)
        escalations = db_manager.get_escalations(limit)
        return jsonify({"escalations": escalations})
        
    except Exception as e:
        return jsonify({"error": f"Error retrieving escalations: {str(e)}"}), 500

@app.route('/stats', methods=['GET'])
def get_stats():
    """Get system statistics."""
    try:
        stats = db_manager.get_session_stats()
        stats["ai_engine_status"] = ai_engine.get_engine_status()
        stats["faq_count"] = len(faq_engine.get_all_faqs())
        return jsonify(stats)
        
    except Exception as e:
        return jsonify({"error": f"Error retrieving stats: {str(e)}"}), 500

@app.route('/cleanup', methods=['POST'])
def cleanup_old_data():
    """
    Clean up old sessions and messages.
    
    Expected JSON payload:
    {
        "days_old": 30 (optional, defaults to 30)
    }
    """
    try:
        data = request.get_json() or {}
        days_old = data.get('days_old', 30)
        
        deleted_count = db_manager.cleanup_old_sessions(days_old)
        
        return jsonify({
            "message": f"Cleanup completed",
            "deleted_records": deleted_count,
            "days_old": days_old
        })
        
    except Exception as e:
        return jsonify({"error": f"Error during cleanup: {str(e)}"}), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(405)
def method_not_allowed(error):
    """Handle 405 errors."""
    return jsonify({"error": "Method not allowed"}), 405

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    # Get configuration from environment variables
    debug_mode = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    port = int(os.getenv('FLASK_PORT', 5000))
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    
    print("AI Customer Support Bot Starting...")
    print(f"FAQ entries loaded: {len(faq_engine.get_all_faqs())}")
    print(f"AI Engine status: {ai_engine.get_engine_status()}")
    print(f"Database initialized: {db_manager.db_path}")
    print(f"Server starting on http://{host}:{port}")
    
    app.run(host=host, port=port, debug=debug_mode)
