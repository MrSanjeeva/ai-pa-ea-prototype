# AI PA/EA Prototype - Monorepo

An intelligent Personal/Executive Assistant that auto-captures tasks from email, calendar, and meeting transcripts.

## 📁 Project Structure

```
/Akshay/
├── .env                          # Environment variables (ADD YOUR OPENAI_API_KEY HERE)
├── .gitignore
├── README.md
├── backend/                      # Python backend + AI pipeline
│   ├── requirements.txt
│   ├── src/
│   │   ├── config.py            # Load env variables
│   │   ├── ingest.py            # Load simulated data
│   │   ├── extract.py           # OpenAI task extraction
│   │   ├── database.py          # SQLite operations
│   │   ├── prioritize.py        # Scoring algorithm
│   │   ├── risk_detector.py     # Risk/blocker detection
│   │   ├── meeting_prep.py      # Meeting preparation
│   │   └── brief.py             # Daily brief generation
│   ├── api/                     # FastAPI REST endpoints
│   │   └── main.py
│   ├── data/                    # Simulated datasets
│   │   ├── emails.json
│   │   ├── calendar.json
│   │   ├── transcripts.json
│   │   └── ground_truth.json
│   ├── outputs/                 # Generated briefs
│   ├── main.py                  # CLI pipeline runner
│   └── evaluate.py              # Metrics calculation
└── frontend/                    # React + Vite dashboard
    ├── package.json
    ├── src/
    │   ├── App.jsx
    │   ├── components/
    │   │   ├── DailyBrief.jsx
    │   │   ├── TaskGraph.jsx
    │   │   ├── MeetingPrep.jsx
    │   │   └── RiskDashboard.jsx
    │   └── api/
    └── public/
```

## 🚀 Quick Start

### 1. **Add Your OpenAI API Key**

```bash
# Edit .env file and replace with your actual key
OPENAI_API_KEY=sk-proj-...
```

### 2. **Backend Setup**

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run the extraction pipeline
python main.py

# Start API server
python api/main.py
```

### 3. **Frontend Setup**

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## 📊 What This Does

1. **Auto-captures** tasks from simulated email/calendar/transcripts
2. **Extracts** tasks, owners, due dates, dependencies using GPT-4
3. **Prioritizes** using weighted scoring (urgency, impact, dependencies)
4. **Detects risks** (overdue tasks, missing owners, blockers)
5. **Generates** daily briefs + meeting prep packets
6. **Visualizes** task graphs and priorities in dashboard

## 🎯 Success Metrics

- Task extraction F1 ≥ 0.85
- Dependency detection recall ≥ 0.70
- Risk false positive rate ≤ 20%

## 🔐 Privacy

- All data is simulated (no real emails/calendars)
- OpenAI API uses zero-retention enterprise mode (can be configured)
- Every task links back to source for explainability

---

**Next Steps:** After adding your OpenAI key, run `cd backend && python main.py` to start!
