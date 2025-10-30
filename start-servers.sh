#!/bin/bash

echo "🚀 Starting AI PA/EA Servers..."
echo ""

# Kill existing processes
echo "🧹 Cleaning up existing processes..."
kill $(lsof -t -i:8000) 2>/dev/null
kill $(lsof -t -i:5173) 2>/dev/null
sleep 2

# Start backend
echo "🔵 Starting Backend API..."
cd /Users/sanjeeva/Desktop/Akshay/backend
source venv/bin/activate
python api/main.py > /tmp/backend.log 2>&1 &
BACKEND_PID=$!
echo "   Backend PID: $BACKEND_PID"
echo "   Logs: /tmp/backend.log"

# Wait for backend to start
sleep 3

# Start frontend
echo ""
echo "🟢 Starting Frontend Dashboard..."
cd /Users/sanjeeva/Desktop/Akshay/frontend
npm run dev > /tmp/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "   Frontend PID: $FRONTEND_PID"
echo "   Logs: /tmp/frontend.log"

# Wait for frontend to start
sleep 5

echo ""
echo "✅ Servers started!"
echo ""
echo "📊 Access the dashboard:"
echo "   🎨 Frontend: http://localhost:5173"
echo "   🔌 Backend API: http://localhost:8000"
echo "   📚 API Docs: http://localhost:8000/docs"
echo ""
echo "📝 View logs:"
echo "   tail -f /tmp/backend.log"
echo "   tail -f /tmp/frontend.log"
echo ""
echo "🛑 To stop servers:"
echo "   kill $BACKEND_PID $FRONTEND_PID"
echo ""
