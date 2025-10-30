# 🧪 AI PA/EA Dashboard - Testing Guide

## ✅ **What You Should See**

### **When You Open http://localhost:5174**

The page loads in ~2 seconds with this layout:

---

### 🎨 **Visual Layout**

```
┌─────────────────────────────────────────────────────┐
│          🤖 AI PA/EA Dashboard                      │
│     Intelligent Personal & Executive Assistant       │
└─────────────────────────────────────────────────────┘

┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐
│  32  │ │  32  │ │  3   │ │  13  │
│Tasks │ │ Open │ │ Deps │ │People│
└──────┘ └──────┘ └──────┘ └──────┘

View Date: [Oct 18, 2024 ▼]

┌─────────────────────┬─────────────────────┐
│  🚨 Risks & Blockers │  📌 Top Tasks       │
│                     │                      │
│  RED ALERT BOX:     │  Task 1              │
│  ⚠️ 5 tasks overdue │  Priority: 50.3      │
│  → Follow up with   │  Owner: ceo@...      │
│     Finance...      │  Due: 2024-10-17     │
│                     │                      │
│  RED ALERT BOX:     │  Task 2              │
│  ⚠️ 2 tasks blocked │  Priority: 50.3      │
│  → Finalize Q4...   │  ...more tasks       │
└─────────────────────┴─────────────────────┘

           AI PA/EA Prototype • FastAPI + React
```

---

## 🔍 **Step-by-Step Testing**

### **Test 1: Page Loads (2 seconds)**

✅ **PASS if you see:**
- Purple gradient background
- White header with robot emoji
- 4 white stat cards with numbers
- White sections below

❌ **FAIL if:**
- Blank white page
- "Loading..." spinner forever
- Error messages

### **Test 2: Stats Display (Immediate)**

✅ **PASS if stat cards show:**
- Total Tasks: **32**
- Open Tasks: **32**
- Dependencies: **3**
- People: **13**

❌ **FAIL if:** All cards show 0 or "undefined"

### **Test 3: Risk Detection (Changes with date)**

**Select Oct 18, 2024** from dropdown:

✅ **PASS if you see TWO red alert boxes:**
1. "5 task(s) overdue" with task list
2. "2 task(s) blocked by overdue items"

**Now select Oct 15, 2024:**

✅ **PASS if you see:**
- Green checkmark: "✓ No critical risks detected"

### **Test 4: Task Display (Right side)**

✅ **PASS if you see tasks like:**
- "Review the vendor contract"
- Blue badge showing "50.3"
- Owner email
- Due date
- "open" status badge

❌ **FAIL if:** 
- Right section is empty
- Says "No tasks available"

### **Test 5: Interactions**

Try these:
1. **Hover over a task card** → Border turns blue
2. **Change date dropdown** → Risk section updates
3. **Stat cards hover** → Cards lift up slightly

---

## 🐛 **Troubleshooting**

### **Problem: Blank Page or Forever Loading**

**Check 1: Is frontend running?**
```bash
curl http://localhost:5174
# Should return HTML
```

**Check 2: Browser console errors**
1. Open browser DevTools (F12 or Cmd+Option+I)
2. Go to Console tab
3. Look for red errors like:
   - "Failed to fetch" → API not running
   - "CORS error" → CORS misconfiguration
   - "Network error" → Port wrong

**Check 3: Is API responding?**
```bash
curl http://localhost:8000/stats
# Should return JSON with task counts
```

### **Problem: Shows "0" for all stats**

**Fix:** API might not be running
```bash
# Check if API is alive
curl http://localhost:8000/

# Restart backend
cd /Users/sanjeeva/Desktop/Akshay/backend
source venv/bin/activate
python api/main.py
```

### **Problem: No risks showing on Oct 18**

**Check API directly:**
```bash
curl "http://localhost:8000/risks?date=2024-10-18"
# Should show JSON with 2 risk objects
```

If API returns data but UI doesn't show it:
- Check browser console for errors
- Try hard refresh: Cmd+Shift+R

---

## 📸 **Expected Screenshots**

### **Oct 15 View** (No Risks)
- Green text: "✓ No critical risks detected"
- 10 tasks visible on right

### **Oct 18 View** (Most Interesting!)
- 2 red alert boxes on left
- First alert: "5 task(s) overdue"
- Second alert: "2 task(s) blocked"
- Same 10 tasks on right

---

## ✅ **Success Criteria**

Your UI is working if:
1. ✅ Page loads in < 3 seconds
2. ✅ Stat cards show 32, 32, 3, 13
3. ✅ Changing date to Oct 18 shows 2 red alerts
4. ✅ Changing date to Oct 15 shows green "no risks"
5. ✅ Right side shows ~10 tasks with priority scores
6. ✅ Tasks have owners, due dates, status badges

---

## 🎯 **Demo Script**

**Say this while demoing:**

> "This is the AI PA/EA dashboard. It automatically extracted 32 tasks from emails, calendar events, and meeting transcripts using OpenAI.
>
> *[Point to stat cards]* You can see we have 32 open tasks, 3 dependencies detected, and 13 people involved.
>
> *[Change date to Oct 18]* When I select October 18th, the risk engine detects 5 overdue tasks and 2 tasks that are blocked because they depend on overdue items.
>
> *[Point to tasks]* Each task shows a priority score calculated using a weighted formula: urgency (35%), impact (25%), dependency (20%), recency (10%), and confidence (10%). 
>
> *[Change to Oct 15]* Earlier in the timeline, there were no risks detected yet.
>
> All of this happens automatically - no manual task tracking required."

---

**Open http://localhost:5174 now and follow the tests above!**
