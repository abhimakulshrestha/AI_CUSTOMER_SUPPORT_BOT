# AI Customer Support Bot

An intelligent customer support chatbot backend built with Flask, OpenAI API, and SQLite. The bot combines FAQ matching with AI-powered responses to provide comprehensive customer support.

## Features

- 🤖 **AI-Powered Responses**: Uses OpenAI GPT-3.5-turbo for intelligent conversation
- 📚 **FAQ Engine**: Smart FAQ matching with similarity search and keyword matching
- 💾 **Session Management**: Persistent conversation history with SQLite database
- 🔄 **Escalation System**: Automatic escalation for low-confidence responses
- 📊 **Analytics**: Track conversations, escalations, and system statistics
- 🌐 **REST API**: Clean REST endpoints for easy integration
- 🔒 **Fallback System**: Rule-based responses when AI is unavailable

## Architecture

```
├── app.py              # Main Flask application
├── ai_engine.py        # OpenAI integration and fallback responses
├── faq_engine.py       # FAQ matching and management
├── db_manager.py       # SQLite database operations
├── utils.py            # Utility functions and constants
├── faq_data.json       # FAQ database
├── requirements.txt    # Python dependencies
├── .env               # Environment configuration
└── README.md          # This file
```

## Quick Start

### 1. Installation

```bash
# Clone or download the project
cd AI_CUSTOMER_SUPPORT_BOT

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Copy the environment template and configure your settings:

```bash
# The .env file is already created with default values
# Edit .env to add your OpenAI API key:
OPENAI_API_KEY=your_actual_openai_api_key_here
```

### 3. Run the Application

```bash
python app.py
```

The server will start on `http://localhost:5000` by default.

## API Endpoints

### Chat Endpoints

#### `POST /chat`
Send a message to the chatbot.

**Request:**
```json
{
    "message": "How do I reset my password?",
    "session_id": "optional-session-id"
}
```

**Response:**
```json
{
    "response": "To reset your password, go to the login page...",
    "session_id": "uuid-session-id",
    "confidence": 0.85,
    "timestamp": "2024-01-15T10:30:00",
    "source": "faq",
    "escalated": false
}
```

#### `GET /chat/history/<session_id>`
Get conversation history for a session.

### FAQ Management

#### `GET /faqs`
Get all FAQ entries.

#### `POST /faqs/search`
Search FAQs by query.

**Request:**
```json
{
    "query": "password reset",
    "limit": 5
}
```

#### `POST /faqs`
Add a new FAQ entry.

**Request:**
```json
{
    "question": "How do I update my profile?",
    "answer": "Go to Account Settings and click Profile...",
    "keywords": ["profile", "update", "settings"]
}
```

### Analytics & Management

#### `GET /health`
System health check and status.

#### `GET /stats`
Get system statistics (messages, sessions, escalations).

#### `GET /escalations`
Get recent escalations.

#### `POST /cleanup`
Clean up old sessions and messages.

**Request:**
```json
{
    "days_old": 30
}
```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | - | Your OpenAI API key |
| `DEFAULT_CONFIDENCE_THRESHOLD` | 0.7 | FAQ matching threshold |
| `ESCALATION_CONFIDENCE_THRESHOLD` | 0.4 | Escalation threshold |
| `FLASK_DEBUG` | False | Enable debug mode |
| `FLASK_PORT` | 5000 | Server port |
| `FLASK_HOST` | 0.0.0.0 | Server host |

### FAQ Configuration

Edit `faq_data.json` to customize your FAQ database:

```json
{
  "faqs": [
    {
      "id": 1,
      "question": "How do I reset my password?",
      "answer": "To reset your password...",
      "keywords": ["password", "reset", "forgot"]
    }
  ]
}
```

## How It Works

1. **Message Processing**: User messages are received via the `/chat` endpoint
2. **FAQ Matching**: The system first tries to match the query against the FAQ database
3. **AI Response**: If no FAQ match is found, the AI engine generates a response
4. **Confidence Scoring**: Each response gets a confidence score
5. **Escalation**: Low-confidence responses are automatically escalated
6. **Session Management**: All conversations are stored with session tracking

## Response Sources

- **FAQ**: Direct match from the FAQ database (highest confidence)
- **OpenAI**: AI-generated response using GPT-3.5-turbo
- **Fallback**: Rule-based responses when AI is unavailable

## Database Schema

The SQLite database includes three main tables:

- **messages**: Chat history with session tracking
- **sessions**: Session metadata and activity tracking  
- **escalations**: Log of escalated queries and reasons

## Development

### Adding New Features

1. **New Endpoints**: Add routes in `app.py`
2. **FAQ Management**: Extend `faq_engine.py`
3. **AI Improvements**: Modify `ai_engine.py`
4. **Database Changes**: Update `db_manager.py`

### Testing

Test the API endpoints using curl or a tool like Postman:

```bash
# Health check
curl http://localhost:5000/health

# Send a message
curl -X POST http://localhost:5000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, I need help"}'
```

## Troubleshooting

### Common Issues

1. **OpenAI API Errors**: Check your API key and internet connection
2. **Database Errors**: Ensure write permissions in the project directory
3. **Import Errors**: Verify all dependencies are installed with `pip install -r requirements.txt`

### Logs

The application provides console output for:
- AI engine initialization status
- FAQ loading confirmation
- Database initialization
- Server startup information

## License

This project is open source and available under the MIT License.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the API documentation
3. Check system health with `/health` endpoint
4. Create an issue with detailed error information
