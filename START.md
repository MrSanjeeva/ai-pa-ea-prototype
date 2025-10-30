# 🚀 AI PA/EA Prototype - Quick Start Guide

## ✅ Current Status: RUNNING!

Both servers are currently running:
- **Backend API**: http://localhost:8000
- **Frontend Dashboard**: http://localhost:5173

## 📊 What You Can Do Now

### View the Dashboard
Open your browser and navigate to: **http://localhost:5173**

You'll see:
- **Stats Cards**: Total tasks, open tasks, dependencies, people involved
- **Date Selector**: Switch between Oct 15-22, 2024 to see different views
- **Risks & Blockers**: Critical alerts for overdue tasks and blocked chains
- **Top Priority Tasks**: Sorted by the weighted priority algorithm

### Explore the API
- **API Documentation**: http://localhost:8000/docs (Interactive Swagger UI)
- **Health Check**: http://localhost:8000/
- **Get All Tasks**: http://localhost:8000/tasks
- **Get Top Tasks**: http://localhost:8000/tasks/top
- **Get Risks**: http://localhost:8000/risks?date=2024-10-18
- **Get Stats**: http://localhost:8000/stats

## 🔄 To Restart Servers (if needed)

### Backend API
```bash
cd /Users/sanjeeva/Desktop/Akshay/backend
source venv/bin/activate
python api/main.py
```

### Frontend Dashboard
```bash
cd /Users/sanjeeva/Desktop/Akshay/frontend
npm run dev
```

## 🔧 To Stop Servers

```bash
# Find and kill backend
kill $(lsof -t -i:8000)

# Find and kill frontend
kill $(lsof -t -i:5173)
```

## 📁 Project Structure

```
/Akshay/
├── backend/               # Python FastAPI backend
│   ├── src/              # Core modules (extract, prioritize, etc.)
│   ├── api/              # FastAPI REST endpoints
│   ├── data/             # Simulated emails, calendar, transcripts
│   ├── outputs/          # Generated daily briefs
│   └── main.py           # Pipeline orchestrator
│
└── frontend/             # React dashboard
    └── src/
        ├── App.jsx       # Main dashboard component
        └── App.css       # Styling
```

## 🎯 Features Demonstrated

### ✅ Implemented
1. **Auto-capture** - Extracted 32 tasks from 20 sources using OpenAI
2. **Task/dependency graph** - SQLite database with full relationships
3. **Prioritization** - Weighted scoring (urgency, impact, dependency, recency, confidence)
4. **Risk detection** - Overdue tasks, missing owners, blocked chains
5. **Daily briefs** - 8 generated briefs with contextual insights
6. **Privacy & explainability** - Every task links to source

### 📊 Test Results
- Tasks extracted: **32**
- Dependencies detected: **3**
- API calls: **20** (~$0.03 cost)
- Processing time: ~40 seconds

## 💡 Tips

- **Change the date** in the dashboard to see how risks change over time
- Oct 18 shows the most interesting risks (5 overdue, 2 blocked)
- All task data is simulated but realistic (from actual executive scenarios)
- The priority scores are calculated using the exact formula from the PDF

## 📝 Next Steps

If you want to:
- **Add more data**: Edit `backend/data/*.json`
- **Rerun extraction**: `cd backend && python main.py`
- **Modify UI**: Edit `frontend/src/App.jsx`
- **Adjust priorities**: Modify weights in `backend/src/config.py`

---

**Built with**: OpenAI GPT-4o-mini, FastAPI, React, SQLite
