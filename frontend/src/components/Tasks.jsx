import { useEffect, useState } from 'react'
import { api } from '../services/api'
import { CheckCircle2, Clock, RefreshCw, CalendarDays, CircleAlert } from 'lucide-react'

export default function Tasks({ onDataChange }) {
  const [tasks, setTasks] = useState([])
  const [filter, setFilter] = useState('all')
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(null)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function loadTasks() {
    setLoading(true)
    setError('')
    try {
      const data = await api.getTasks()
      setTasks(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadTasks()
  }, [])

  async function changeStatus(id, status) {
    setBusy(id)
    setError('')
    setMessage('')
    try {
      await api.updateTaskStatus(id, status)
      setMessage(`Task marked ${status}.`)
      await loadTasks()
      await onDataChange?.()
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(null)
    }
  }

  async function reschedule(id) {
    setBusy(id)
    setError('')
    setMessage('')
    try {
      const savedCapacity = Number(localStorage.getItem('smartstudy_daily_minutes'))
      const dailyCapacity = savedCapacity >= 30 && savedCapacity <= 480 ? savedCapacity : 120
      const result = await api.rescheduleTask(id, dailyCapacity)
      setMessage(`Task rescheduled to ${result.new_date}.`)
      await loadTasks()
      await onDataChange?.()
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(null)
    }
  }

  const visibleTasks = tasks.filter(task =>
    filter === 'all' || task.status === filter
  )

  const counts = {
    all: tasks.length,
    planned: tasks.filter(t => t.status === 'planned').length,
    completed: tasks.filter(t => t.status === 'completed').length,
    missed: tasks.filter(t => t.status === 'missed').length,
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold">My Study Tasks</h2>
        <p className="text-slate-400 text-sm mt-1">
          Track your study sessions and stay on schedule.
        </p>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {Object.entries(counts).map(([key, value]) => (
          <button
            key={key}
            onClick={() => setFilter(key)}
            className={`rounded-xl border p-4 text-left ${
              filter === key
                ? 'border-violet-500 bg-violet-500/10'
                : 'border-white/10 bg-[#111729]'
            }`}
          >
            <p className="text-xs text-slate-400 capitalize">{key} tasks</p>
            <p className="text-2xl font-bold mt-1">{value}</p>
          </button>
        ))}
      </div>

      {error && (
        <div className="rounded-xl bg-red-500/10 border border-red-500/30 p-4 text-red-300">
          {error}
        </div>
      )}

      {message && (
        <div className="rounded-xl bg-emerald-500/10 border border-emerald-500/30 p-4 text-emerald-300">
          {message}
        </div>
      )}

      <div className="flex justify-between items-center gap-3">
        <h3 className="font-bold text-lg capitalize">{filter} sessions</h3>
        <button
          onClick={loadTasks}
          disabled={loading}
          className="text-sm text-violet-300 flex items-center gap-2"
        >
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {loading ? (
        <p className="text-slate-400 p-6 text-center">Loading tasks...</p>
      ) : visibleTasks.length === 0 ? (
        <div className="rounded-2xl bg-[#111729] border border-white/10 p-8 text-center">
          <CalendarDays size={30} className="mx-auto text-slate-500 mb-3" />
          <p className="font-semibold">No tasks found</p>
          <p className="text-sm text-slate-400 mt-1">
            Generate a study plan to add sessions here.
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {visibleTasks.map(task => (
            <div
              key={task.id}
              className="rounded-2xl bg-[#111729] border border-white/10 p-4"
            >
              <div className="flex justify-between items-start gap-3">
                <div>
                  <p className="font-semibold">{task.title}</p>
                  <p className="text-xs text-slate-400 mt-1">
                    {new Date(`${task.scheduled_date}T00:00:00`).toLocaleDateString(
                      undefined,
                      { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' }
                    )}
                  </p>
                </div>
                <span className={`text-xs capitalize rounded-full px-3 py-1 ${
                  task.status === 'completed'
                    ? 'bg-emerald-500/15 text-emerald-300'
                    : task.status === 'missed'
                    ? 'bg-red-500/15 text-red-300'
                    : 'bg-violet-500/15 text-violet-300'
                }`}>
                  {task.status}
                </span>
              </div>

              <div className="flex gap-4 text-xs text-slate-400 mt-3">
                <span className="flex items-center gap-1">
                  <Clock size={14} /> {task.duration_minutes} minutes
                </span>
                <span>Priority: {task.priority}</span>
              </div>

              {task.status === 'planned' && (
                <div className="flex flex-wrap gap-2 mt-4">
                  <button
                    disabled={busy !== null}
                    onClick={() => changeStatus(task.id, 'completed')}
                    className="rounded-lg bg-emerald-600/20 text-emerald-300 px-3 py-2 text-xs flex items-center gap-1 disabled:opacity-50"
                  >
                    <CheckCircle2 size={14} /> Complete
                  </button>
                  <button
                    disabled={busy !== null}
                    onClick={() => changeStatus(task.id, 'missed')}
                    className="rounded-lg bg-red-500/15 text-red-300 px-3 py-2 text-xs flex items-center gap-1 disabled:opacity-50"
                  >
                    <CircleAlert size={14} /> Mark missed
                  </button>
                </div>
              )}

              {task.status === 'missed' && (
                <button
                  disabled={busy !== null}
                  onClick={() => reschedule(task.id)}
                  className="mt-4 rounded-lg bg-violet-600/20 text-violet-300 px-3 py-2 text-xs flex items-center gap-2 disabled:opacity-50"
                >
                  <RefreshCw size={14} /> Reschedule automatically
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
