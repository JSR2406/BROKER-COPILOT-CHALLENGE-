# 🚀 Broker Copilot - Quick Start Guide

## ⚡ 5-Minute Setup

### Prerequisites
- Python 3.11+
- Node.js 18+
- Google Gemini API Key ([Get one here](https://makersuite.google.com/app/apikey))

---

## Step 1: Get Your API Key (2 minutes)

1. Visit https://makersuite.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key (starts with `AIzaSy...`)

---

## Step 2: Backend Setup (2 minutes)

```bash
# Navigate to backend
cd broker-copilot/backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure API key
echo GOOGLE_API_KEY=AIzaSy_your_actual_key_here > .env
```

**Start Backend:**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

✅ Backend running at: http://localhost:8000
✅ API Docs at: http://localhost:8000/docs

---

## Step 3: Frontend Setup (3 minutes)

**⚠️ IMPORTANT**: First, create the remaining component files!

### Option A: Manual Creation (Recommended)
Copy all component code from **Part 2** documentation into these files:
- Layout components (MainLayout.tsx, Layout.css)
- Dashboard components (Dashboard.tsx, MetricsCard.tsx, Dashboard.css)
- Pipeline components (PipelineTable.tsx, PriorityBadge.tsx, Pipeline.css, PipelinePage.tsx)
- Brief components (BriefViewer.tsx, SourceCitation.tsx, Brief.css)
- QA components (QAChat.tsx, MessageBubble.tsx, QA.css)
- Styles (Common.css, App.css, index.css)

### Option B: Use Provided Code
All code is in the Part 2 documentation - simply create each file and paste the code.

**Then install and run:**

```bash
# Navigate to frontend
cd ../frontend

# Install dependencies
npm install

# Copy environment file
copy .env.example .env

# Start development server
npm start
```

✅ Frontend opens at: http://localhost:3000

---

## Step 4: Test the Application (2 minutes)

### Quick Smoke Test

1. **Dashboard** (http://localhost:3000)
   - ✅ See 4 metric cards
   - ✅ View timeline chart
   - ✅ Click "View Full Pipeline"

2. **Pipeline** (http://localhost:3000/pipeline)
   - ✅ See 20 sample renewals
   - ✅ Sort by priority
   - ✅ Click "Generate Brief" on P001

3. **Brief Viewer** (auto-opens after generation)
   - ✅ See policy details
   - ✅ View communications
   - ✅ Check source citations

4. **QA Assistant** (http://localhost:3000/qa)
   - ✅ Ask: "What is the status of policy P001?"
   - ✅ See answer with confidence score
   - ✅ View source citations

---

## 🎯 What You Should See

### Dashboard
```
📊 Total Renewals: 20
🔴 High Priority: 8
💰 Premium at Risk: $3,155,000
⏰ Next 30 Days: 5
```

### Pipeline
- 20 policies sorted by priority score
- Color-coded priority badges
- Source links for each record
- Filter and sort options

### Brief (for P001 - Acme Corporation)
- Policy details ($150,000 premium)
- Recent email communications
- Upcoming meetings
- AI-recommended actions
- Complete source citations

### QA Assistant
- Natural language interface
- Confidence scoring
- Source attribution
- Suggested questions

---

## 🐛 Troubleshooting

### Backend Issues

**"Module not found" error:**
```bash
pip install -r requirements.txt
```

**"GOOGLE_API_KEY not found":**
```bash
# Check .env file exists in backend/
# Verify it contains: GOOGLE_API_KEY=your_key_here
```

**Port 8000 already in use:**
```bash
# Use different port
uvicorn app.main:app --port 8001
```

### Frontend Issues

**"Cannot find module" errors:**
```bash
# Delete and reinstall
rm -rf node_modules package-lock.json
npm install
```

**"Failed to compile" errors:**
- Ensure all component files are created
- Check for typos in file names
- Verify all imports are correct

**API connection errors:**
- Verify backend is running on port 8000
- Check `.env` has `REACT_APP_API_URL=http://localhost:8000`
- Look for CORS errors in browser console

---

## 📝 Next Steps

### 1. Complete Frontend (if not done)
- Create all component files from Part 2
- Copy CSS files
- Test each page

### 2. Run Tests
```bash
cd backend
pip install -r tests/requirements-test.txt
pytest tests/ -v
```

### 3. Record Demo
- Follow `DEMO_SCRIPT.md`
- Record 5-7 minute video
- Show all key features

### 4. Submit
- Create GitHub repository
- Upload demo video
- Fill submission form

---

## 🎬 Demo Flow

1. **Start**: Dashboard overview
2. **Navigate**: Pipeline → show 20 renewals
3. **Generate**: Click "Generate Brief" for P001
4. **Review**: Show brief with sources
5. **Ask**: QA question "How many renewals in 30 days?"
6. **Highlight**: Source citations throughout
7. **End**: Return to dashboard

---

## 📚 Documentation

- **README.md** - Main documentation
- **SETUP.md** - Detailed setup guide
- **PROJECT_SUMMARY.md** - Complete overview
- **DEMO_SCRIPT.md** - Video script
- **SUBMISSION_CHECKLIST.md** - Submission tracking

---

## 🆘 Need Help?

1. Check `PROJECT_SUMMARY.md` for complete status
2. Review `SUBMISSION_CHECKLIST.md` for tasks
3. See `frontend/README.md` for frontend details
4. All component code is in **Part 2**

---

## ✅ Success Checklist

- [ ] Backend running on port 8000
- [ ] Frontend running on port 3000
- [ ] Can view dashboard
- [ ] Can see pipeline
- [ ] Can generate brief
- [ ] Can ask QA questions
- [ ] Source citations visible
- [ ] All tests passing

---

## 🎉 You're Ready!

Once all components are created and the app runs successfully:

1. ✅ Test all features
2. ✅ Record demo video
3. ✅ Create GitHub repo
4. ✅ Submit to Techfest

**Total setup time**: ~15 minutes (including component creation)

**Good luck! 🚀**

---

*Broker Copilot - Techfest IIT Bombay 2025*
