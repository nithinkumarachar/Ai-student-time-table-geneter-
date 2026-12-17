import { useState, useEffect } from 'react'
import { api } from './services/api'
import Auth from './Auth.jsx'
import Subjects from './components/Subjects.jsx'
import Analytics from './components/Analytics.jsx'
import StudyPlanner from './components/StudyPlanner.jsx'
import Tasks from './components/Tasks.jsx'
import { LayoutDashboard, CalendarDays, BookOpen, ClipboardList, ChartNoAxesCombined, BrainCircuit, Bell, Clock, CheckCircle2, Circle, Flame, Target, Menu, X, LogOut } from 'lucide-react'
import { ResponsiveContainer, BarChart, Bar, XAxis, Tooltip } from 'recharts'

const initialTasks = [
  { id: 1, title: 'Data Structures – Trees', time: '9:00 AM', done: true },
  { id: 2, title: 'Database Management Systems', time: '11:00 AM', done: false },
  { id: 3, title: 'Operating Systems', time: '2:00 PM', done: false },
  { id: 4, title: 'Computer Networks', time: '4:00 PM', done: false },
]


export default function App() {
  const [active, setActive] = useState('Overview')
  const [tasks, setTasks] = useState([])
  const [authenticated, setAuthenticated] = useState(() => Boolean(localStorage.getItem('smartstudy_token')))
  const [menuOpen, setMenuOpen] = useState(false)
  const [subjects, setSubjects] = useState([])
  const [analytics, setAnalytics] = useState(null)
  const [intelligence, setIntelligence] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!authenticated) return

    async function loadDashboard() {
      setLoading(true)
      setError('')

      try {
        await api.getMe()
        const [subjectData, taskData, analyticsData, intelligenceData] = await Promise.all([
          api.getSubjects(),
          api.getTasks(),
          api.getAnalytics(),
          api.getIntelligence(),
        ])

        setSubjects(subjectData)
        setTasks(taskData.map(task => ({
          id: task.id,
          title: task.title,
          time: task.scheduled_date,
          done: task.status === 'completed',
          status: task.status,
        })))
        setAnalytics(analyticsData)
        setIntelligence(intelligenceData)
      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }

    loadDashboard()
  }, [authenticated])


  async function refreshAnalytics() {
    try {
      const [analyticsData, intelligenceData] = await Promise.all([
        api.getAnalytics(),
        api.getIntelligence(),
      ])
      setAnalytics(analyticsData)
      setIntelligence(intelligenceData)
    } catch (err) {
      setError(err.message)
    }
  }

  const completed = tasks.filter(t => t.done).length

  async function toggleTask(id) {
    const task = tasks.find(t => t.id === id)

    if (!task || !task.status) {
      setError("Please reload your saved tasks before updating them.")
      return
    }

    const nextStatus = task.status === "completed" ? "planned" : "completed"

    try {
      await api.updateTaskStatus(id, nextStatus)
      setTasks(current => current.map(t =>
        t.id === id
          ? { ...t, done: nextStatus === "completed", status: nextStatus }
          : t
      ))
      setError("")
    } catch (err) {
      setError(err.message)
    }
  }

  const navigation = [
    ['Overview', LayoutDashboard],
    ['Study Planner', CalendarDays],
    ['My Subjects', BookOpen],
    ['Tasks', ClipboardList],
    ['Analytics', ChartNoAxesCombined],
  ]

  if (!authenticated) return <Auth onAuthenticated={() => setAuthenticated(true)} />

  return (
    <div className="min-h-screen bg-[#080b16] text-white flex">
      <aside className={`${menuOpen ? 'flex' : 'hidden'} md:flex fixed md:static z-20 w-64 h-screen bg-[#0d1222] border-r border-white/10 p-5 flex-col`}>
        <div className="flex items-center gap-3 mb-10">
          <div className="w-11 h-11 rounded-xl bg-gradient-to-br from-violet-600 to-blue-500 flex items-center justify-center">
            <BrainCircuit size={25} />
          </div>
          <div>
            <h1 className="font-bold text-lg">SmartStudy</h1>
            <p className="text-xs text-violet-300">AI PRO</p>
          </div>
          <button className="ml-auto md:hidden" onClick={() => setMenuOpen(false)}>
            <X />
          </button>
        </div>

        <p className="text-xs text-slate-500 uppercase tracking-widest mb-4">
          Workspace
        </p>

        <nav className="space-y-2">
          {navigation.map(([name, Icon]) => (
            <button key={name}
              onClick={() => { setActive(name); setMenuOpen(false) }}
              className={`w-full flex items-center gap-3 p-3 rounded-xl text-sm ${
                active === name
                  ? 'bg-violet-600/20 text-violet-300'
                  : 'text-slate-400 hover:bg-white/5'
              }`}>
              <Icon size={19} /> {name}
            </button>
          ))}
        </nav>

        <div className="mt-auto rounded-2xl p-4 bg-violet-600/10 border border-violet-500/20">
          <BrainCircuit className="text-violet-300 mb-3" size={25} />
          <p className="font-semibold text-sm">Study smarter</p>
          <p className="text-xs text-slate-400 mt-1">
            Build consistent habits, one session at a time.
          </p>
        </div>
      </aside>

      <main className="flex-1 min-w-0 p-4 md:p-8">
        <header className="flex items-center justify-between mb-8">
          <div className="flex items-center gap-3">
            <button className="md:hidden" onClick={() => setMenuOpen(true)}>
              <Menu />
            </button>
            <div>
              <p className="text-slate-400 text-sm">Your learning workspace</p>
              <h2 className="text-2xl font-bold">{active}</h2>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <Bell className="text-slate-300" />
            <button
              onClick={() => {
                api.logout()
                setAuthenticated(false)
                setTasks([])
                setSubjects([])
                setAnalytics(null)
              }}
              className="flex items-center gap-2 rounded-xl border border-white/10 px-3 py-2 text-sm text-slate-300 hover:bg-white/10"
              title="Log out"
            >
              <LogOut size={17} />
              <span>Log out</span>
            </button>
            <div className="w-10 h-10 rounded-full bg-violet-600 flex items-center justify-center font-bold">
              S
            </div>
          </div>
        </header>        {active === 'Overview' ? (
          <>
        <section className="mb-8">
          <div className="rounded-3xl p-6 md:p-8 bg-gradient-to-r from-violet-700 to-blue-700">
            <p className="text-violet-100 text-sm mb-2">YOUR ACADEMIC JOURNEY</p>
            <h3 className="text-3xl font-bold mb-2">Make today count.</h3>
            <p className="text-sm text-blue-100 mb-5">
              Small focused sessions create remarkable progress.
            </p>
            <button onClick={() => setActive('Study Planner')}
              className="bg-white text-violet-800 font-semibold px-5 py-3 rounded-xl text-sm">
              Open Study Planner
            </button>
          </div>
        </section>

        <section className="grid grid-cols-2 lg:grid-cols-4 gap-3 md:gap-5 mb-8">
          {[
            ['Study Hours', '22.5h', Clock],
            ['Tasks Done', `${completed}/${tasks.length}`, CheckCircle2],
            ['Study Streak', '7 days', Flame],
            ['Focus Score', '86%', Target],
          ].map(([label, value, Icon]) => (
            <div key={label} className="bg-[#111729] border border-white/5 rounded-2xl p-5">
              <div className="flex justify-between mb-4">
                <span className="text-slate-400 text-sm">{label}</span>
                <Icon size={19} className="text-violet-400" />
              </div>
              <p className="text-2xl font-bold">{value}</p>
              <p className="text-xs text-slate-500 mt-2">Illustrative demo metric</p>
            </div>
          ))}
        </section>

        <section className="grid grid-cols-1 xl:grid-cols-3 gap-5">
          <div className="xl:col-span-2 bg-[#111729] border border-white/5 rounded-2xl p-5">
            <h3 className="font-bold mb-1">Weekly study activity</h3>
            <p className="text-xs text-slate-500 mb-5">Hours from sessions you actually completed this week</p>
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={analytics?.weekly_study_activity || []}>
                  <XAxis dataKey="day" stroke="#64748b" />
                  <Tooltip formatter={(value) => [`${value} hours`, 'Study time']} />
                  <Bar dataKey="hours" fill="#8b5cf6" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="bg-[#111729] border border-white/5 rounded-2xl p-5">
            <h3 className="font-bold mb-2">Daily progress</h3>
            <p className="text-xs text-slate-500 mb-6">Tasks completed today</p>
            <div className="text-center py-8">
              <p className="text-5xl font-bold text-violet-400">
                {Math.round(completed / tasks.length * 100)}%
              </p>
              <p className="text-sm text-slate-400 mt-3">
                {completed} of {tasks.length} tasks complete
              </p>
            </div>
          </div>
        </section>        <section className="mt-5 bg-[#111729] border border-white/5 rounded-2xl p-5">
          <div className="flex justify-between items-center mb-5">
            <div>
              <h3 className="font-bold">Today's study tasks</h3>
              <p className="text-xs text-slate-500 mt-1">
                Tap a task to update its status
              </p>
            </div>
            <span className="text-violet-300 text-sm">My Tasks</span>
          </div>

          <div className="space-y-3">
            {tasks.map(task => (
              <button key={task.id}
                onClick={() => toggleTask(task.id)}
                className="w-full flex items-center gap-3 p-3 rounded-xl bg-[#171f33] text-left hover:bg-[#202943]">
                {task.done
                  ? <CheckCircle2 className="text-emerald-400 shrink-0" />
                  : <Circle className="text-slate-500 shrink-0" />}
                <span className={`flex-1 text-sm ${
                  task.done ? 'line-through text-slate-500' : 'text-slate-200'
                }`}>
                  {task.title}
                </span>
                <span className="text-xs text-slate-500">{task.time}</span>
              </button>
            ))}
          </div>
        </section>

          </>
        ) : active === 'Study Planner' ? (
          <StudyPlanner />
        ) : active === 'Tasks' ? (
          <Tasks onDataChange={refreshAnalytics} />
        ) : active === 'My Subjects' ? (
          <Subjects />
        ) : active === 'Analytics' ? (
          <Analytics analytics={analytics} intelligence={intelligence} />
        ) : (
          <div className="rounded-2xl bg-[#111729] border border-white/10 p-6">
            <h3 className="text-lg font-bold">{active}</h3>
            <p className="text-slate-400 mt-2">This screen is being connected.</p>
          </div>
        )}
        <footer className="text-center text-xs text-slate-600 py-8">
          SmartStudy AI Pro · Student productivity workspace
        </footer>
      </main>
    </div>
  )
}
