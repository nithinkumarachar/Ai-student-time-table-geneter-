import { useEffect, useState } from 'react'
import { api } from '../services/api'
import { ArrowLeft, Plus, Trash2, CheckCircle2, Circle, BookOpen } from 'lucide-react'

export default function SubjectDetail({ subject, onBack, onProgressChange }) {
  const [chapters, setChapters] = useState([])
  const [title, setTitle] = useState('')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  async function loadChapters() {
    setLoading(true)
    try {
      const data = await api.getChapters(subject.id)
      setChapters(data)
      setError('')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadChapters()
  }, [subject.id])

  async function addChapter(e) {
    e.preventDefault()
    if (!title.trim()) return
    setSaving(true)
    try {
      await api.createChapter(subject.id, { title: title.trim() })
      setTitle('')
      await loadChapters()
      await onProgressChange()
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  async function toggleChapter(chapter) {
    try {
      await api.updateChapter(subject.id, chapter.id, {
        is_completed: !chapter.is_completed
      })
      await loadChapters()
      await onProgressChange()
    } catch (err) {
      setError(err.message)
    }
  }

  async function renameChapter(chapter) {
    const newTitle = window.prompt('Enter chapter name:', chapter.title)
    if (newTitle === null || !newTitle.trim()) return
    try {
      await api.updateChapter(subject.id, chapter.id, {
        title: newTitle.trim()
      })
      await loadChapters()
    } catch (err) {
      setError(err.message)
    }
  }

  async function removeChapter(chapter) {
    if (!window.confirm(`Delete "${chapter.title}"?`)) return
    try {
      await api.deleteChapter(subject.id, chapter.id)
      await loadChapters()
      await onProgressChange()
    } catch (err) {
      setError(err.message)
    }
  }

  const unnamedCount = Math.max(0, subject.total_chapters - chapters.length)
  const daysLeft = subject.exam_date
    ? Math.ceil((new Date(subject.exam_date + 'T00:00:00').getTime() - new Date(new Date().toDateString()).getTime()) / 86400000)
    : null

  return (
    <div className="space-y-6">
      <button onClick={onBack} className="flex items-center gap-2 text-violet-300 hover:text-white">
        <ArrowLeft size={18} /> Back to My Subjects
      </button>

      <div className="bg-[#111729] border border-white/5 rounded-2xl p-5 space-y-4">
        <div className="flex items-center gap-3">
          <div className="p-3 rounded-xl bg-violet-500/10 text-violet-300">
            <BookOpen size={24} />
          </div>
          <div>
            <h2 className="text-xl font-bold">{subject.name}</h2>
            <p className="text-sm text-slate-400">Difficulty: {subject.difficulty}/5</p>
          </div>
        </div>

        <div className="flex justify-between text-sm">
          <span className="text-slate-400">Overall syllabus progress</span>
          <span className="text-violet-300 font-semibold">{subject.progress_percentage}%</span>
        </div>
        <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
          <div className="h-full bg-gradient-to-r from-violet-500 to-blue-500" style={{ width: `${subject.progress_percentage}%` }} />
        </div>
        <div className="flex flex-wrap justify-between gap-2 text-xs text-slate-400">
          <span>{subject.completed_chapters}/{subject.total_chapters} completed</span>
          <span>{subject.progress_status}</span>
        </div>
        <div className="grid grid-cols-2 gap-3 pt-3 border-t border-white/5 text-sm">
          <div>
            <p className="text-slate-400">Exam countdown</p>
            <p className="font-semibold mt-1">
              {daysLeft === null ? 'Not set' : daysLeft < 0 ? 'Exam date passed' : daysLeft === 0 ? 'Today' : `${daysLeft} days left`}
            </p>
          </div>
          <div>
            <p className="text-slate-400">Weekly target</p>
            <p className="font-semibold mt-1">{subject.weekly_target_minutes} minutes</p>
          </div>
        </div>
      </div>

      <div className="bg-[#111729] border border-white/5 rounded-2xl p-5 space-y-4">
        <div>
          <h3 className="font-bold text-lg">Chapter tracker</h3>
          <p className="text-sm text-slate-400 mt-1">Track each chapter individually.</p>
        </div>

        {unnamedCount > 0 && (
          <p className="text-xs text-amber-300 bg-amber-500/10 rounded-xl p-3">
            {unnamedCount} existing chapters are currently stored as a progress count without individual names. Add their names below to track them individually.
          </p>
        )}

        <form onSubmit={addChapter} className="flex gap-2">
          <input
            value={title}
            onChange={e => setTitle(e.target.value)}
            maxLength={200}
            required
            placeholder="Enter chapter name"
            className="min-w-0 flex-1 bg-[#171f33] border border-white/10 rounded-xl px-3 py-3 text-white outline-none focus:border-violet-500"
          />
          <button disabled={saving} className="bg-violet-600 hover:bg-violet-500 disabled:opacity-50 rounded-xl px-4 text-sm font-semibold flex items-center gap-2">
            <Plus size={18} /> Add
          </button>
        </form>

        {error && <p className="text-sm text-red-400">{error}</p>}

        {loading ? (
          <p className="text-sm text-slate-400">Loading chapters...</p>
        ) : chapters.length === 0 ? (
          <p className="text-sm text-slate-400 py-4 text-center">No named chapters yet. Add your first chapter above.</p>
        ) : (
          <div className="space-y-2">
            {chapters.map(chapter => (
              <div key={chapter.id} className="flex items-center gap-3 bg-[#171f33] rounded-xl p-3">
                <button onClick={() => toggleChapter(chapter)} aria-label="Toggle chapter completion" className="text-violet-300 shrink-0">
                  {chapter.is_completed ? <CheckCircle2 size={21} /> : <Circle size={21} />}
                </button>
                <button onClick={() => toggleChapter(chapter)} className={`text-left flex-1 min-w-0 text-sm ${chapter.is_completed ? 'text-slate-500 line-through' : 'text-white'}`}>
                  {chapter.title}
                </button>
                <button onClick={() => removeChapter(chapter)} aria-label="Delete chapter" className="text-red-400 p-1 shrink-0">
                  <Trash2 size={17} />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
