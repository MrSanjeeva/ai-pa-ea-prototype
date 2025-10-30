import { useState, useEffect } from 'react'
import './App.css'

const API_URL = 'http://localhost:8000'

function App() {
  const [stats, setStats] = useState(null)
  const [tasks, setTasks] = useState([])
  const [risks, setRisks] = useState([])
  const [loading, setLoading] = useState(true)
  const [selectedDate, setSelectedDate] = useState('2024-10-18')

  useEffect(() => {
    fetchData()
  }, [selectedDate])

  const fetchData = async () => {
    try {
      setLoading(true)
      
      // Fetch stats
      const statsRes = await fetch(`${API_URL}/stats`)
      const statsData = await statsRes.json()
      setStats(statsData)
      
      // Fetch top tasks
      const tasksRes = await fetch(`${API_URL}/tasks/top?limit=10`)
      const tasksData = await tasksRes.json()
      setTasks(tasksData)
      
      // Fetch risks
      const risksRes = await fetch(`${API_URL}/risks?date=${selectedDate}`)
      const risksData = await risksRes.json()
      setRisks(risksData)
      
      setLoading(false)
    } catch (error) {
      console.error('Error fetching data:', error)
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
        <p>Loading AI PA/EA Dashboard...</p>
      </div>
    )
  }

  return (
    <div className="app">
      <header className="header">
        <h1>🤖 AI PA/EA Dashboard</h1>
        <p>Intelligent Personal & Executive Assistant Prototype</p>
      </header>

      {/* Stats Cards */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-value">{stats?.total_tasks || 0}</div>
          <div className="stat-label">Total Tasks</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{stats?.open_tasks || 0}</div>
          <div className="stat-label">Open Tasks</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{stats?.dependencies || 0}</div>
          <div className="stat-label">Dependencies</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{stats?.people || 0}</div>
          <div className="stat-label">People</div>
        </div>
      </div>

      {/* Date Selector */}
      <div className="date-selector">
        <label>View Date: </label>
        <select value={selectedDate} onChange={(e) => setSelectedDate(e.target.value)}>
          <option value="2024-10-15">Oct 15, 2024</option>
          <option value="2024-10-16">Oct 16, 2024</option>
          <option value="2024-10-17">Oct 17, 2024</option>
          <option value="2024-10-18">Oct 18, 2024</option>
          <option value="2024-10-19">Oct 19, 2024</option>
          <option value="2024-10-20">Oct 20, 2024</option>
          <option value="2024-10-21">Oct 21, 2024</option>
          <option value="2024-10-22">Oct 22, 2024</option>
        </select>
      </div>

      <div className="main-content">
        {/* Risks Section */}
        <section className="section risks-section">
          <h2>🚨 Risks & Blockers</h2>
          {risks.length === 0 ? (
            <div className="no-risks">✓ No critical risks detected</div>
          ) : (
            <div className="risks-list">
              {risks.map((risk, idx) => (
                <div key={idx} className={`risk-card ${risk.severity}`}>
                  <div className="risk-header">
                    <span className="risk-badge">{risk.severity.toUpperCase()}</span>
                    <span className="risk-type">{risk.type.replace('_', ' ')}</span>
                  </div>
                  <p className="risk-message">{risk.message}</p>
                  {risk.tasks && risk.tasks.length > 0 && (
                    <ul className="risk-tasks">
                      {risk.tasks.map((task, i) => (
                        <li key={i}>
                          {task.title}
                          {task.owner && <span className="task-owner"> ({task.owner})</span>}
                          {task.due_date && <span className="task-due"> [due: {task.due_date}]</span>}
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              ))}
            </div>
          )}
        </section>

        {/* Top Tasks Section */}
        <section className="section tasks-section">
          <h2>📌 Top Priority Tasks</h2>
          <div className="tasks-list">
            {tasks.length === 0 ? (
              <p className="no-tasks">No tasks available</p>
            ) : (
              tasks.map((task) => (
                <div key={task.id} className="task-card">
                  <div className="task-header">
                    <h3 className="task-title">{task.title}</h3>
                    <span className={`priority-badge priority-${Math.floor(task.priority / 20)}`}>
                      {task.priority.toFixed(1)}
                    </span>
                  </div>
                  <div className="task-details">
                    <div className="task-meta">
                      <span>👤 {task.owner_email || 'Unassigned'}</span>
                      <span>📅 {task.due_date || 'No deadline'}</span>
                      <span className={`status-badge status-${task.status}`}>
                        {task.status}
                      </span>
                    </div>
                    <div className="task-confidence">
                      Confidence: {(task.confidence * 100).toFixed(0)}%
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </section>
      </div>

      <footer className="footer">
        <p>AI PA/EA Prototype • Powered by OpenAI GPT-4o-mini • Built with FastAPI + React</p>
      </footer>
    </div>
  )
}

export default App
