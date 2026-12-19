# Broker Copilot - AI-Powered Renewal Orchestration Assistant

An experimental AI agent system with **Voice Assistant** that helps insurance brokers manage renewal pipelines, generate client briefs, and answer questions using live data from multiple sources.

🎤 **NEW**: Voice-enabled QA with speech-to-text input and text-to-speech output!

## 🎯 Features

### 1. **Intelligent Pipeline Management**
- Automatically populates renewal pipeline from CRM data
- Calculates priority scores based on multiple factors:
  - Premium value (30%)
  - Time to expiry (25%)
  - Email engagement (20%)
  - Policy status (15%)
  - Policy type (10%)
- Filters and sorts renewals by priority

### 2. **One-Page Brief Generation**
- Generates comprehensive renewal briefs in < 10 seconds
- Aggregates data from CRM, Email, and Calendar
- Includes:
  - Executive summary
  - Key facts
  - Recent communications
  - Risk assessment
  - Recommended next actions
- Full source attribution

### 3. **Intelligent Q&A with Voice Assistant** 🎤
- Answer broker questions using live data
- **Voice Input**: Speak questions naturally with microphone button
- **Voice Output**: Listen to responses with text-to-speech
- Searches across CRM, Email, and Calendar systems
- Provides confidence scores
- Cites specific sources
- Browser-based speech recognition (Chrome, Edge, Safari)

### 4. **Analytics Dashboard**
- Total renewals tracking
- High-priority policy identification
- Premium at risk calculations
- Time-based segmentation (30/60/90 days)

## 🎤 Voice Assistant

The QA component now includes voice capabilities:

**Features:**
- 🎤 **Speech-to-Text**: Click microphone to speak questions
- 🔊 **Text-to-Speech**: Listen to assistant responses
- ⚡ **Auto-Submit**: Questions automatically sent when you stop speaking
- 🎨 **Visual Feedback**: Pulsing animations and status indicators
- 🌐 **Browser Support**: Works in Chrome, Edge, and Safari

**See [VOICE_ASSISTANT.md](VOICE_ASSISTANT.md) for detailed usage instructions.**

## 🏗️ Architecture

```
broker-copilot/
├── backend/
│   ├── app/
│   │   ├── agents/          # AI agents (Pipeline, Brief, QA)
│   │   ├── connectors/      # Data connectors (CRM, Email, Calendar)
│   │   ├── models/          # Pydantic schemas
│   │   └── utils/           # Configuration
│   ├── data/                # Sample CSV data
│   ├── requirements.txt
│   └── .env
└── frontend/                # (To be implemented)
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

### Installation

1. **Clone or navigate to the project**
```bash
cd broker-copilot/backend
```

2. **Set up environment variables**

Edit `.env` file and add your Gemini API key:
```env
GOOGLE_API_KEY=your_actual_api_key_here
ENVIRONMENT=development
DEBUG=True
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the server**
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

## 📡 API Endpoints

### Health Check
```bash
GET /health
```

### Pipeline Management
```bash
# Get renewal pipeline
GET /api/pipeline?days=90&status=Active

# Explain priority score
GET /api/pipeline/priority/{policy_id}
```

### Brief Generation
```bash
# Generate one-page brief
POST /api/brief/{policy_id}
```

### Q&A
```bash
# Ask a question
POST /api/qa
Body: {"question": "What policies are expiring this month?"}
```

### Analytics
```bash
# Get analytics summary
GET /api/analytics/summary
```

## 🧪 Testing the API

### Using curl

**Get Pipeline:**
```bash
curl http://localhost:8000/api/pipeline
```

**Generate Brief:**
```bash
curl -X POST http://localhost:8000/api/brief/P001
```

**Ask Question:**
```bash
curl -X POST http://localhost:8000/api/qa \
  -H "Content-Type: application/json" \
  -d '{"question": "How many policies are expiring in the next 30 days?"}'
```

### Using Browser

Visit `http://localhost:8000/docs` for interactive API documentation (Swagger UI)

## 📊 Sample Data

The system comes with sample data for 20 insurance policies:

- **Policies**: 20 commercial insurance policies
- **Emails**: 20 client communications
- **Calendar**: 10 upcoming meetings
- **Teams**: 5 internal messages
- **Broker Apps**: 5 policy endorsements

All data is stored in CSV files in `backend/data/`

## 🤖 AI Agents

### Pipeline Agent
- **Model**: Gemini 2.0 Flash
- **Temperature**: 0.3 (focused, consistent)
- **Purpose**: Priority scoring and pipeline management

### Brief Generator Agent
- **Model**: Gemini 2.0 Flash
- **Temperature**: 0.4 (balanced creativity)
- **Purpose**: Generate comprehensive renewal briefs

### QA Agent
- **Model**: Gemini 2.0 Flash
- **Temperature**: 0.2 (highly factual)
- **Purpose**: Answer questions with live data

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GOOGLE_API_KEY` | Google Gemini API key | Required |
| `ENVIRONMENT` | Environment (development/production) | development |
| `DEBUG` | Enable debug mode | True |

### Data Paths

Data files are located in `backend/data/`:
- `policies.csv` - CRM policy data
- `emails.csv` - Email communications
- `calendar.csv` - Calendar events
- `teams.csv` - Teams messages
- `broker_app.csv` - Broker applications

## 📈 Priority Scoring Algorithm

Priority scores are calculated on a 0-100 scale:

```python
Score = Premium Factor (30%) 
      + Time to Expiry (25%) 
      + Email Engagement (20%) 
      + Status (15%) 
      + Policy Type (10%)
```

**Premium Factor:**
- > $100k: 30 points
- $50k-$100k: 20 points
- < $50k: 10 points

**Time to Expiry:**
- ≤ 30 days: 25 points
- 31-60 days: 20 points
- 61-90 days: 15 points
- > 90 days: 10 points

**Email Engagement:**
- > 5 emails: 20 points
- 3-5 emails: 15 points
- < 3 emails: 5 points

## 🔒 Security Notes

⚠️ **For Production Deployment:**

1. **Never commit `.env` file** - Add to `.gitignore`
2. **Use environment-specific CORS** - Update `allow_origins` in `main.py`
3. **Add authentication** - Implement OAuth or API keys
4. **Use HTTPS** - Deploy behind reverse proxy (nginx)
5. **Rate limiting** - Add rate limiting middleware
6. **Input validation** - Already implemented via Pydantic

## 🐛 Troubleshooting

### Issue: "Module not found" errors
**Solution**: Ensure you're in the `backend` directory and run:
```bash
pip install -r requirements.txt
```

### Issue: "GOOGLE_API_KEY not found"
**Solution**: Check your `.env` file has the correct API key

### Issue: "CSV file not found"
**Solution**: Ensure all CSV files are in `backend/data/` directory

### Issue: Port 8000 already in use
**Solution**: Use a different port:
```bash
uvicorn app.main:app --port 8001
```

## 📝 Example Workflows

### Workflow 1: Morning Pipeline Review
```bash
# 1. Get high-priority renewals
curl http://localhost:8000/api/pipeline?days=30

# 2. Generate brief for top policy
curl -X POST http://localhost:8000/api/brief/P006

# 3. Check analytics
curl http://localhost:8000/api/analytics/summary
```

### Workflow 2: Client Meeting Prep
```bash
# 1. Generate comprehensive brief
curl -X POST http://localhost:8000/api/brief/P001

# 2. Ask specific questions
curl -X POST http://localhost:8000/api/qa \
  -H "Content-Type: application/json" \
  -d '{"question": "What communications have we had with Acme Corporation?"}'
```

## 🚧 Roadmap

### Phase 2 (Frontend)
- [ ] React/Next.js dashboard
- [ ] Interactive pipeline visualization
- [ ] Brief PDF export
- [ ] Real-time notifications

### Phase 3 (Advanced Features)
- [ ] Email auto-drafting
- [ ] Meeting scheduler integration
- [ ] Predictive renewal likelihood
- [ ] Multi-language support

## 📄 License

This is a demonstration project for educational purposes.

## 🤝 Contributing

This is a complete implementation ready for use. Feel free to extend and customize for your needs.

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review API documentation at `/docs`
3. Examine log output for error details

---

**Built with:**
- FastAPI
- LangChain
- Google Gemini 2.0
- Pandas
- Pydantic

**Version:** 1.0.0

## Engineering review

| Implementation area | Code or documentation |
| --- | --- |
| Renewal orchestration and service logic | [`backend`](backend) |
| Broker dashboard | [`frontend`](frontend) |
| Voice design | [`VOICE_ASSISTANT.md`](VOICE_ASSISTANT.md) |
| System test entry | [`test_system.py`](test_system.py) |
| Recorded verification | [`TEST_REPORT.md`](TEST_REPORT.md) |

Use fictional broker/client records. Validate brief generation and provider failures independently; historical reports do not certify the current build.

For code review, open a scoped [issue](https://github.com/JSR2406/BROKER-COPILOT-CHALLENGE-/issues) or [pull request](https://github.com/JSR2406/BROKER-COPILOT-CHALLENGE-/pulls) with a reproducible case and the relevant verification result.
