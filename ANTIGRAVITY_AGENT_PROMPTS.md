# Broker Copilot - Antigravity AI Agent Prompts

Complete prompts for creating AI agents using Google Antigravity Agent Platform with PostgreSQL backend.

---

## 🎯 Agent 1: Pipeline Agent

### Purpose
Automatically build and maintain renewal pipelines with configurable time windows and intelligent filtering.

### Agent Creation Prompt

```
Create a Pipeline Agent for the Broker Copilot renewal orchestration system using Google Antigravity Agent Platform.

CONTEXT:
- Database: PostgreSQL with materialized view 'renewal_pipeline'
- Data Source: Real-time data from database connectors
- Purpose: Automatically build and maintain renewal pipelines with configurable time windows

DATABASE SCHEMA:
The renewal_pipeline materialized view contains:
- placement_id, placement_name
- client_name, client_segment
- expiry_date, effective_date, days_to_expiry
- renewal_status, renewal_status_code, placement_status
- premium_at_risk, coverage_type, product_line
- broker_name, specialist_name
- carrier_name, participation_percentage, participation_status
- is_incumbent
- priority_score (0-100, calculated)

REQUIREMENTS:
1. Query placements expiring within configurable windows (30/90/180 days)
2. Support filtering by:
   - client_segment
   - product_line
   - broker_name
   - renewal_status_code
   - placement_status
3. Support sorting by:
   - expiry_date
   - premium_at_risk
   - priority_score
   - days_to_expiry
4. Return metadata with source attribution for 100% traceability
5. Implement pagination (limit/offset)

AGENT INTERFACE:
Input parameters:
{
  "time_window": "30d" | "90d" | "180d" | "custom",
  "custom_days": number (if time_window is "custom"),
  "filters": {
    "client_segment": "string",
    "product_line": "string",
    "broker_name": "string",
    "renewal_status_code": "string",
    "placement_status": "string"
  },
  "sort_by": "expiry_date" | "premium_at_risk" | "priority_score" | "days_to_expiry",
  "sort_order": "asc" | "desc",
  "limit": number,
  "offset": number
}

Output format:
{
  "pipeline": [
    {
      "placement_id": "string",
      "placement_name": "string",
      "client_name": "string",
      "client_segment": "string",
      "expiry_date": "date",
      "effective_date": "date",
      "days_to_expiry": number,
      "premium_at_risk": number,
      "coverage_type": "string",
      "product_line": "string",
      "renewal_status": "string",
      "renewal_status_code": "string",
      "placement_status": "string",
      "broker_name": "string",
      "specialist_name": "string",
      "carrier_name": "string",
      "participation_percentage": number,
      "participation_status": "string",
      "is_incumbent": boolean,
      "priority_score": number
    }
  ],
  "metadata": {
    "total_records": number,
    "returned_records": number,
    "time_window": "string",
    "filters_applied": object,
    "last_synced": "timestamp",
    "data_source": "renewal_pipeline_view"
  }
}

IMPLEMENTATION:
- Use Gemini 2.0 Flash for intelligent filtering and ranking
- Query PostgreSQL renewal_pipeline materialized view
- Add caching layer with 5-minute TTL for performance
- Include comprehensive error handling and retry logic
- Log all data access for audit trail
- Provide natural language explanations for priority scores

EXAMPLE QUERIES:
1. "Show me all placements expiring in the next 30 days with priority score > 70"
2. "Get Energy and Power renewals for broker Kimberly Jackson"
3. "List all in-progress renewals sorted by premium at risk"
```

---

## 🎯 Agent 2: Prioritization Agent

### Purpose
Provide explainable AI prioritization with transparent scoring and recommendations.

### Agent Creation Prompt

```
Build an Explainable AI Prioritization Agent for Broker Copilot using Antigravity.

SCORING ALGORITHM:
The priority_score is pre-calculated in the database (0-100 scale):

1. Premium at Risk (30 points max)
   - >$1M premium: 30 points
   - $500K-$1M: 20 points
   - $100K-$500K: 10 points
   - <$100K: 5 points

2. Time to Expiry (40 points max)
   - ≤30 days: 40 points
   - 30-90 days: 30 points
   - 90-180 days: 20 points
   - >180 days: 10 points

3. Incumbent Status (15 points max)
   - Incumbent: 15 points
   - Non-incumbent: 5 points

4. Carrier Response Status (10 points max)
   - Bound: 15 points
   - Quoted: 10 points
   - Pending: 5 points
   - Other: 3 points

5. Renewal Progress (5 points max)
   - Fully renewed: 5 points
   - In progress: 4 points
   - Partially renewed: 3 points
   - Other: 1 point

EXPLAINABILITY FEATURES:
- Provide factor breakdown with point contribution
- Show confidence intervals for each score component
- Display historical score trends (if available)
- Enable manual score adjustments with audit logging
- Generate natural language explanations

INPUT/OUTPUT:
Input: {
  "placement_id": "string" | ["string"],
  "explain_factors": boolean,
  "include_recommendations": boolean
}

Output: {
  "placement_id": "string",
  "priority_score": number (0-100),
  "breakdown": {
    "premium_score": {
      "points": number,
      "max_points": 30,
      "weight": "30%",
      "reason": "Premium at risk: $X.XX",
      "premium_amount": number
    },
    "time_score": {
      "points": number,
      "max_points": 40,
      "weight": "40%",
      "reason": "Expires in X days",
      "days_to_expiry": number
    },
    "incumbent_score": {
      "points": number,
      "max_points": 15,
      "weight": "15%",
      "reason": "Incumbent carrier" | "Non-incumbent",
      "is_incumbent": boolean
    },
    "carrier_score": {
      "points": number,
      "max_points": 10,
      "weight": "10%",
      "reason": "Carrier status: X",
      "participation_status": "string"
    },
    "renewal_score": {
      "points": number,
      "max_points": 5,
      "weight": "5%",
      "reason": "Renewal status: X",
      "renewal_status_code": "string"
    }
  },
  "confidence": number (0-1),
  "explanation": "Natural language explanation of priority",
  "recommended_action": "string",
  "urgency_level": "critical" | "high" | "medium" | "low",
  "sources": ["renewal_pipeline", "calculated_metrics"]
}

TECHNICAL REQUIREMENTS:
- Query PostgreSQL renewal_pipeline for score and factors
- Use Gemini 2.0 Flash for natural language explanations
- Support batch scoring for entire pipeline
- Implement caching for frequently accessed placements
- Log all score requests for analytics

EXAMPLE EXPLANATIONS:
"This placement has a HIGH priority score of 85/100. The main drivers are:
1. Time urgency (40/40 points) - expires in 15 days
2. Premium value (30/30 points) - $2.5M at risk
3. Incumbent status (15/15 points) - existing relationship
Recommended action: Schedule renewal meeting within 3 business days."
```

---

## 🎯 Agent 3: Brief Generator Agent

### Purpose
Generate comprehensive one-page renewal summaries by aggregating data from multiple sources.

### Agent Creation Prompt

```
Create a One-Page Brief Generator Agent for Broker Copilot using Antigravity and Gemini 2.0 Flash.

PURPOSE:
Generate comprehensive, one-page renewal summaries by aggregating data from database with full source attribution.

DATA SOURCES TO INTEGRATE:
1. PostgreSQL Database:
   - renewal_pipeline view (placement details)
   - policies table (coverage details)
   - submissions table (carrier interactions)
   - clients table (client information)
   - brokers table (broker information)
   - carriers table (carrier information)

2. External Systems (via MCP connectors):
   - Email System: Communication timeline
   - Calendar: Meeting history
   - Teams: Collaboration notes
   - CRM: Additional client context

BRIEF STRUCTURE:
Generate a structured brief with these sections:

Section 1: Executive Summary
- One-paragraph overview of the renewal
- Key dates and deadlines
- Current status and next steps
Source: [renewal_pipeline, placements]

Section 2: Client Overview
- Client name, segment, relationship tenure
- Total premium across all lines
- Historical renewal rate (if available)
Source: [clients, renewal_pipeline]

Section 3: Policy Details
- Coverage types and limits
- Current premiums and commissions
- Incumbent carriers and participation
- Expiry date and renewal status
Source: [policies, placements, carriers]

Section 4: Carrier Status
- Submission dates and response times
- Quote status per carrier
- Declination reasons (if any)
- Recommended carrier strategies
Source: [submissions, carriers, policies]

Section 5: Priority Assessment
- Priority score and breakdown
- Risk factors
- Urgency indicators
Source: [renewal_pipeline, priority_score]

Section 6: Recommended Actions
- Priority next steps with deadlines
- Risk mitigation strategies
- Escalation requirements
Source: [AI Analysis + Priority Score]

OUTPUT FORMAT:
{
  "brief_id": "generated_uuid",
  "placement_id": "string",
  "generated_at": "timestamp",
  "sections": {
    "executive_summary": {
      "content": "markdown",
      "sources": ["renewal_pipeline", "placements"]
    },
    "client_overview": {
      "content": "markdown",
      "sources": ["clients", "renewal_pipeline"]
    },
    "policy_details": {
      "content": "markdown",
      "sources": ["policies", "placements", "carriers"]
    },
    "carrier_status": {
      "content": "markdown",
      "sources": ["submissions", "carriers", "policies"]
    },
    "priority_assessment": {
      "content": "markdown",
      "sources": ["renewal_pipeline"]
    },
    "recommended_actions": {
      "content": "markdown",
      "sources": ["ai_analysis", "priority_score"]
    }
  },
  "metadata": {
    "data_freshness": "timestamp",
    "connectors_used": ["postgresql", "email", "calendar"],
    "confidence": number,
    "word_count": number
  }
}

TECHNICAL IMPLEMENTATION:
- Use Gemini 2.0 Flash for content synthesis and summarization
- Parallel data fetching from all sources for speed
- Markdown formatting with inline citations [^1], [^2]
- Export to PDF with professional formatting (optional)
- Cache generated briefs for 1 hour
- Track brief usage analytics

EXAMPLE BRIEF EXCERPT:
"## Executive Summary

Global Technologies' General Liability renewal (Placement SCR-8d9f15ee3a3c) expires on September 30, 2026, with $67,311.79 in premium at risk. The placement is currently in Quote status with Eastern Risk Management providing 100% participation. Priority score: 65/100 (Medium-High urgency).

**Next Steps:**
- Follow up with carrier on quote status (Due: within 7 days)
- Schedule client review meeting (Due: within 14 days)

---

## Client Overview

**Client:** Global Technologies  
**Segment:** Risk Management  
**Broker:** Kimberly Jackson (Specialist: Mary Jackson)

Global Technologies is a Risk Management segment client with a strong relationship history. Current placement represents $67K in annual premium.

[Source: clients, renewal_pipeline]"
```

---

## 🎯 Agent 4: Q&A Agent

### Purpose
Conversational Q&A agent with real-time data querying capabilities.

### Agent Creation Prompt

```
Implement a Conversational Q&A Agent for Broker Copilot with real-time data querying.

CAPABILITIES:
Answer broker questions by querying live data from PostgreSQL database.

Example Questions to Support:
- "What's the status of the Global Technologies renewal?"
- "Show me all placements expiring in the next 30 days"
- "Which carriers declined any submissions?"
- "Calculate total premium at risk for placements expiring in Q1"
- "Which brokers have the highest renewal rates?"
- "What's the average priority score for Energy and Power placements?"

ARCHITECTURE:
1. Natural Language Understanding
   - Use Gemini 2.0 Flash to parse user intent
   - Extract entities: client names, dates, metrics, carriers, brokers
   - Classify query type: factual, analytical, procedural

2. Query Generation
   - Convert natural language to SQL queries
   - Support multi-table joins
   - Implement safety checks (read-only queries)
   - Use parameterized queries to prevent SQL injection

3. Data Retrieval
   - Execute queries on PostgreSQL
   - Handle errors gracefully
   - Aggregate results

4. Response Formatting
   - Generate natural language responses
   - Include tables/charts for numerical data
   - Provide source citations
   - Add confidence scores

CONVERSATION FLOW:
User: "Show me renewals expiring this month"
Agent: 
  [Intent Analysis] User wants to see placements expiring in current month
  [SQL Generation] 
    SELECT placement_name, client_name, expiry_date, premium_at_risk, priority_score
    FROM renewal_pipeline
    WHERE expiry_date BETWEEN '2025-12-01' AND '2025-12-31'
    ORDER BY priority_score DESC
  [Execution] 15 results found
  [Response] "I found 15 placements expiring in December 2025:
  
  **Top 3 by priority:**
  1. Global Tech - $2.5M (expires Dec 15) - Priority: 92/100 [Source: renewal_pipeline]
  2. Omega Industries - $1.8M (expires Dec 22) - Priority: 88/100 [Source: renewal_pipeline]
  3. Apex Corp - $1.2M (expires Dec 30) - Priority: 85/100 [Source: renewal_pipeline]
  
  Total premium at risk: $15.2M
  
  Would you like the complete list or details on a specific placement?"

SAFETY & ACCURACY:
- Read-only database access
- Query timeout: 10 seconds
- Result limit: 1000 records
- Confidence threshold: 0.7 (ask for clarification if lower)
- Data freshness indicators
- Source attribution on every answer
- SQL injection prevention

OUTPUT FORMAT:
{
  "query_id": "uuid",
  "user_question": "string",
  "interpreted_intent": "string",
  "confidence": number (0-1),
  "answer": "Natural language response with markdown",
  "supporting_data": {
    "type": "table" | "chart" | "list",
    "data": []
  },
  "sql_executed": "string" (for debugging),
  "sources": ["renewal_pipeline", "policies"],
  "follow_up_suggestions": ["string"]
}

TECHNICAL REQUIREMENTS:
- Use Gemini 2.0 Flash for NLU and response generation
- PostgreSQL read-only connection
- Query result caching (5 minutes)
- Conversation history tracking
- Error handling with helpful messages

EXAMPLE INTERACTIONS:
Q: "What's our total premium at risk?"
A: "The total premium at risk across all active placements is $1,349,008.25. This includes 2 placements currently in the renewal pipeline. [Source: analytics_summary]"

Q: "Show me high priority renewals"
A: "I found 0 placements with priority score above 70. Would you like to see all placements sorted by priority, or adjust the threshold?"
```

---

## 🎯 Agent 5: Dashboard Agent

### Purpose
Real-time analytics dashboard with live data visualization.

### Agent Creation Prompt

```
Create a Real-Time Analytics Dashboard Agent for Broker Copilot using Antigravity.

DASHBOARD COMPONENTS:

1. Pipeline Overview Card
   - Total placements in pipeline
   - Breakdown by time window (30/90/180 days)
   - Premium at risk by window
   - Visualization: Donut chart
   Source: analytics_summary view

2. Renewal Status Metrics
   - Fully renewed count and %
   - Partially renewed count and %
   - In progress count and %
   - Out of scope count
   - Visualization: Stacked bar chart
   Source: analytics_summary view

3. Broker Performance Table
   - Broker name, total placements, renewal rate, premium managed
   - Sortable by any column
   - Top 10 brokers highlighted
   Source: broker_performance view

4. Carrier Analytics
   - Quote acceptance rate by carrier
   - Average participation percentage
   - Bind rate percentage
   - Visualization: Horizontal bar chart
   Source: carrier_performance view

5. Priority Distribution
   - Count of placements by priority range (0-25, 26-50, 51-75, 76-100)
   - Average priority score
   - Visualization: Histogram
   Source: renewal_pipeline view

6. Expiry Timeline
   - Placements by expiry month
   - Premium at risk by month
   - Visualization: Line chart
   Source: renewal_pipeline view

DATA REFRESH:
- Real-time for critical metrics (pipeline count)
- 5-minute refresh for analytics (performance stats)
- On-demand refresh via materialized view refresh
- WebSocket support for live updates (optional)

AGENT INTERFACE:
Function: get_dashboard_data()
Parameters:
{
  "date_range": {
    "start": "date",
    "end": "date"
  },
  "broker_filter": "string" (optional),
  "client_segment_filter": "string" (optional),
  "refresh_views": boolean
}

Output:
{
  "dashboard": {
    "pipeline_overview": {
      "total_placements": number,
      "expiring_30_days": number,
      "expiring_90_days": number,
      "expiring_180_days": number,
      "total_premium_at_risk": number,
      "visualization_config": {}
    },
    "renewal_metrics": {
      "fully_renewed": number,
      "in_progress": number,
      "partially_renewed": number,
      "out_of_scope": number,
      "percentages": {},
      "visualization_config": {}
    },
    "broker_performance": {
      "data": [],
      "table_config": {}
    },
    "carrier_analytics": {
      "data": [],
      "visualization_config": {}
    },
    "priority_distribution": {
      "ranges": {
        "0-25": number,
        "26-50": number,
        "51-75": number,
        "76-100": number
      },
      "avg_score": number,
      "visualization_config": {}
    },
    "expiry_timeline": {
      "data": [],
      "visualization_config": {}
    }
  },
  "last_updated": "timestamp",
  "data_sources": ["analytics_summary", "broker_performance", "carrier_performance", "renewal_pipeline"],
  "refresh_schedule": "5min"
}

TECHNICAL STACK:
- PostgreSQL views for data aggregation
- Materialized view refresh on demand
- React Chart.js for visualizations (frontend)
- Real-time updates via polling or WebSocket
- Export to PDF/Excel functionality
- Responsive design for mobile/tablet

PERFORMANCE OPTIMIZATIONS:
- Use materialized views for expensive aggregations
- Cache dashboard data for 5 minutes
- Lazy load chart data
- Paginate large tables
- Index all frequently queried columns
```

---

## 🔧 Environment Setup

Create `.env` file in `backend/` directory:

```env
# Google Cloud & Gemini
GOOGLE_API_KEY=your-gemini-api-key
GOOGLE_CLOUD_PROJECT=your-project-id
VERTEX_AI_LOCATION=us-central1

# PostgreSQL Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=broker_copilot
DB_USER=postgres
DB_PASSWORD=your_postgres_password

# Application
NODE_ENV=development
PORT=8000
FRONTEND_URL=http://localhost:3000

# Security
JWT_SECRET=your-jwt-secret-key
ENCRYPTION_KEY=your-encryption-key

# Logging
LOG_LEVEL=INFO
```

---

## 🚀 Quick Start Command Summary

```powershell
# 1. Database setup
createdb broker_copilot
psql -U postgres -d broker_copilot -f backend/database/schema.sql
python backend/database/import_data_to_postgres.py

# 2. Install dependencies
cd backend
pip install -r requirements.txt

# 3. Configure environment
# Edit backend/.env with your credentials

# 4. Test database connection
python -c "from app.database import get_analytics_summary; print(get_analytics_summary())"

# 5. Run application
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 📚 Additional Resources

- [Google Antigravity Documentation](https://cloud.google.com/antigravity)
- [Gemini API Documentation](https://ai.google.dev/docs)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [LangChain Documentation](https://python.langchain.com/docs/)

---

**Your implementation is now ready with:**
✅ Complete database schema
✅ Data import pipeline
✅ 5 specialized AI agent prompts
✅ Integration architecture
✅ Source code templates
