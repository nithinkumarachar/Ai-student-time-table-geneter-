import { useEffect, useState } from 'react'
import { api } from '../services/api'
import { BrainCircuit, CalendarDays, Clock, Save, RefreshCw } from 'lucide-react'

export default function StudyPlanner() {
  const [days, setDays] = useState(7)
  const [dailyMinutes, setDailyMinutes] = useState(() => {
    const saved = Number(localStorage.getItem('smartstudy_daily_minutes'))
    return saved >= 30 && saved <= 480 ? saved : 120
  })
  const [plan, setPlan] = useState([])
  const [subjects, setSubjects] = useState([])
  const [loading, setLoading] = useState(false)
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    localStorage.setItem('smartstudy_daily_minutes', String(dailyMinutes))
  }, [dailyMinutes])

  useEffect(() => {
    api.getSubjects()
      .then(setSubjects)
      .catch(err => setError(err.message))
  }, [])

  async function generatePlan() {
    setLoading(true)
    setError('')
    setMessage('')
    setSaved(false)
    try {
      const result = await api.generateStudyPlan(days, dailyMinutes)
      setPlan(result.plan || [])
      setMessage(
        `${result.sessions_generated || 0} sessions generated · ${result.total_study_minutes || 0} study minutes`
      )
    } catch (err) {
      setError(err.message)
      setPlan([])
    } finally {
      setLoading(false)
    }
  }

  async function savePlan() {
    setSaving(true)
    setError('')
    try {
      const result = await api.generateAndSaveStudyPlan(days, dailyMinutes)
      setSaved(true)
      setPlan([])
      setMessage(
        `${result.sessions_saved || 0} sessions saved successfully · ${result.total_study_minutes || 0} study minutes`
      )
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  const grouped = plan.reduce((groups, session) => {
    const date = session.date
    if (!groups[date]) groups[date] = []
    groups[date].push(session)
    return groups
  }, {})

  return (
    <div className="space-y-6">
      <div className="rounded-3xl bg-gradient-to-r from-violet-700 to-blue-700 p-6 md:p-8">
        <BrainCircuit size={30} className="mb-3" />
        <h3 className="text-2xl font-bold">AI Study Planner</h3>
        <p className="text-sm text-violet-100 mt-2">
          Build a practical study schedule based on your subjects, exam urgency,
          chapter backlog and previous performance.
        </p>
      </div>

      <div className="rounded-2xl bg-[#111729] border border-white/10 p-5 space-y-5">
        <h3 className="font-bold text-lg">Plan settings</h3>

        <div>
          <label className="block text-sm text-slate-400 mb-2">Planning duration</label>
          <select
            value={days}
            onChange={e => setDays(Number(e.target.value))}
            className="w-full rounded-xl bg-[#080b16] border border-white/10 p-3 text-white"
          >
            <option value={7}>7 days</option>
            <option value={14}>14 days</option>
            <option value={30}>30 days</option>
          </select>
        </div>

        <div>
          <label className="block text-sm text-slate-400 mb-2">
            Daily study time: {dailyMinutes} minutes
          </label>
          <input
            type="range"
            min="30"
            max="480"
            step="30"
            value={dailyMinutes}
            onChange={e => setDailyMinutes(Number(e.target.value))}
            className="w-full accent-violet-500"
          />
          <div className="flex justify-between text-xs text-slate-500">
            <span>30 min</span><span>8 hours</span>
          </div>
        </div>

        <p className="text-sm text-slate-400">
          {subjects.length} subjects available for planning.
        </p>

        <button
          onClick={generatePlan}
          disabled={loading || subjects.length === 0}
          className="w-full rounded-xl bg-violet-600 hover:bg-violet-500 disabled:opacity-50 p-3 font-semibold flex justify-center items-center gap-2"
        >
          {loading ? <RefreshCw className="animate-spin" size={18} /> : <BrainCircuit size={18} />}
          {loading ? 'Generating plan...' : 'Generate Study Plan'}
        </button>
      </div>

      {error && (
        <div className="rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-red-300">
          {error}
        </div>
      )}

      {message && (
        <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-4 text-emerald-300">
          {message}
        </div>
      )}

      {plan.length > 0 && (
        <div className="rounded-2xl bg-[#111729] border border-white/10 p-5 space-y-5">
          <div className="flex items-center justify-between gap-3">
            <h3 className="font-bold text-lg">Your generated schedule</h3>
            <span className="text-xs text-violet-300">{plan.length} sessions</span>
          </div>

          {Object.entries(grouped).map(([date, sessions]) => (
            <div key={date} className="space-y-3">
              <h4 className="text-sm font-semibold text-violet-300 flex items-center gap-2">
                <CalendarDays size={16} />
                {new Date(`${date}T00:00:00`).toLocaleDateString(undefined, {
                  weekday: 'long', day: 'numeric', month: 'short'
                })}
              </h4>

              {sessions.map((session, index) => (
                <div
                  key={`${date}-${session.subject_id}-${index}`}
                  className="rounded-xl bg-[#171f33] border border-white/5 p-4"
                >
                  <div className="flex justify-between items-start gap-3">
                    <div>
                      <p className="font-semibold">{session.subject}</p>
                      <p className="text-xs text-slate-400 mt-1">{session.reason}</p>
                    </div>
                    <span className="text-xs text-violet-300">
                      Priority {session.priority}
                    </span>
                  </div>
                  <p className="text-sm text-slate-300 mt-3 flex items-center gap-2">
                    <Clock size={15} /> {session.duration_minutes} minutes
                  </p>
                </div>
              ))}
            </div>
          ))}

          <button
            onClick={savePlan}
            disabled={saving || saved}
            className="w-full rounded-xl bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 p-3 font-semibold flex items-center justify-center gap-2"
          >
            <Save size={18} />
            {saving ? 'Saving...' : saved ? 'Plan Saved' : 'Save Plan to My Tasks'}
          </button>
        </div>
      )}
    </div>
  )
}
