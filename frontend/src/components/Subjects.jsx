
import { useEffect, useState } from 'react'
import { api } from '../services/api'
import SubjectDetail from './SubjectDetail.jsx'
import { Plus, Pencil, Trash2, BookOpen, X, Loader2 } from 'lucide-react'

const emptyForm = {
  name: '',
  difficulty: 3,
  exam_date: '',
  total_chapters: 0,
  completed_chapters: 0,
  weekly_target_minutes: 300,
}

export default function Subjects() {
  const [subjects, setSubjects] = useState([])
  const [selectedSubject, setSelectedSubject] = useState(null)
  const [form, setForm] = useState(emptyForm)
  const [editingId, setEditingId] = useState(null)
  const [showForm, setShowForm] = useState(false)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  async function loadSubjects() {
    setLoading(true)
    try {
      const data = await api.getSubjects()
      setSubjects(data)
      setError('')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadSubjects()
  }, [])

  function updateField(e) {
    setForm(current => ({
      ...current,
      [e.target.name]: e.target.value,
    }))
  }

  function startEdit(subject) {
    setEditingId(subject.id)
    setForm({
      name: subject.name,
      difficulty: subject.difficulty,
      exam_date: subject.exam_date || '',
      total_chapters: subject.total_chapters,
      completed_chapters: subject.completed_chapters,
      weekly_target_minutes: subject.weekly_target_minutes,
    })
    setShowForm(true)
    setError('')
  }

  function resetForm() {
    setForm(emptyForm)
    setEditingId(null)
    setShowForm(false)
    setError('')
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setSaving(true)
    setError('')

    const data = {
      ...form,
      difficulty: Number(form.difficulty),
      total_chapters: Number(form.total_chapters),
      completed_chapters: Number(form.completed_chapters),
      weekly_target_minutes: Number(form.weekly_target_minutes),
      exam_date: form.exam_date || null,
    }

    try {
      if (editingId) {
        await api.updateSubject(editingId, data)
      } else {
        await api.createSubject(data)
      }

      resetForm()
      await loadSubjects()
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  async function deleteSubject(id) {
    if (!window.confirm('Delete this subject?')) return

    try {
      await api.deleteSubject(id)
      await loadSubjects()
    } catch (err) {
      setError(err.message)
    }
  }

  if (selectedSubject) {
    const currentSubject = subjects.find(item => item.id === selectedSubject.id) || selectedSubject
    return (
      <SubjectDetail
        subject={currentSubject}
        onBack={() => setSelectedSubject(null)}
        onProgressChange={loadSubjects}
      />
    )
  }

  const inputClass =
    'w-full bg-[#171f33] border border-white/10 rounded-xl p-3 text-white outline-none focus:border-violet-500'

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between gap-3">
        <div>
          <h2 className="text-xl font-bold">My Subjects</h2>
          <p className="text-sm text-slate-400 mt-1">
            Track your syllabus and exam preparation.
          </p>
        </div>

        <button
          onClick={() => {
            resetForm()
            setShowForm(true)
          }}
          className="flex items-center gap-2 bg-violet-600 hover:bg-violet-500 rounded-xl px-4 py-3 text-sm font-semibold"
        >
          <Plus size={18} />
          Add Subject
        </button>
      </div>

      {error && (
        <p className="text-sm text-red-400 bg-red-500/10 p-3 rounded-xl">
          {error}
        </p>
      )}

      {showForm && (
        <form
          onSubmit={handleSubmit}
          className="bg-[#111729] border border-white/10 rounded-2xl p-5 space-y-4"
        >
          <div className="flex justify-between items-center">
            <h3 className="font-bold">
              {editingId ? 'Edit Subject' : 'Add New Subject'}
            </h3>
            <button type="button" onClick={resetForm}>
              <X size={20} />
            </button>
          </div>

          <div>
            <label className="text-sm text-slate-400">Subject name</label>
            <input
              className={inputClass}
              name="name"
              value={form.name}
              onChange={updateField}
              minLength={2}
              maxLength={150}
              required
              placeholder="e.g. Data Structures"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="text-sm text-slate-400">Difficulty (1–5)</label>
              <select
                className={inputClass}
                name="difficulty"
                value={form.difficulty}
                onChange={updateField}
              >
                {[1, 2, 3, 4, 5].map(n => (
                  <option key={n} value={n}>{n}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="text-sm text-slate-400">Exam date</label>
              <input
                className={inputClass}
                type="date"
                name="exam_date"
                value={form.exam_date}
                onChange={updateField}
              />
            </div>

            <div>
              <label className="text-sm text-slate-400">Total chapters</label>
              <input
                className={inputClass}
                type="number"
                name="total_chapters"
                min="0"
                value={form.total_chapters}
                onChange={updateField}
              />
            </div>

            <div>
              <label className="text-sm text-slate-400">Completed chapters</label>
              <input
                className={inputClass}
                type="number"
                name="completed_chapters"
                min="0"
                max={form.total_chapters}
                value={form.completed_chapters}
                onChange={updateField}
              />
            </div>
          </div>

          <div>
            <label className="text-sm text-slate-400">
              Weekly study target (minutes)
            </label>
            <input
              className={inputClass}
              type="number"
              name="weekly_target_minutes"
              min="30"
              max="3000"
              value={form.weekly_target_minutes}
              onChange={updateField}
              required
            />
          </div>

          <button
            type="submit"
            disabled={saving}
            className="w-full bg-gradient-to-r from-violet-600 to-blue-600 rounded-xl p-3 font-semibold disabled:opacity-50"
          >
            {saving ? 'Saving...' : editingId ? 'Update Subject' : 'Save Subject'}
          </button>
        </form>
      )}

      {loading ? (
        <div className="flex justify-center p-10">
          <Loader2 className="animate-spin text-violet-400" />
        </div>
      ) : subjects.length === 0 ? (
        <div className="text-center bg-[#111729] rounded-2xl p-10 border border-white/5">
          <BookOpen size={35} className="mx-auto text-violet-400 mb-3" />
          <h3 className="font-semibold">No subjects yet</h3>
          <p className="text-sm text-slate-400 mt-2">
            Add your first subject to start tracking your syllabus.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {subjects.map(subject => (
            <div
              key={subject.id}
              role="button"
              tabIndex={0}
              onClick={() => setSelectedSubject(subject)}
              onKeyDown={e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); setSelectedSubject(subject) } }}
              className="bg-[#111729] border border-white/5 rounded-2xl p-5 cursor-pointer hover:border-violet-500/40 transition-colors"
            >
              <div className="flex justify-between gap-3">
                <div>
                  <h3 className="font-bold text-lg">{subject.name}</h3>
                  <p className="text-xs text-slate-400 mt-1">
                    Difficulty: {subject.difficulty}/5
                  </p>
                </div>

                <div className="flex gap-2">
                  <button
                    onClick={e => { e.stopPropagation(); startEdit(subject) }}
                    className="p-2 rounded-lg bg-white/5 text-violet-300"
                    aria-label="Edit subject"
                  >
                    <Pencil size={17} />
                  </button>
                  <button
                    onClick={e => { e.stopPropagation(); deleteSubject(subject.id) }}
                    className="p-2 rounded-lg bg-white/5 text-red-400"
                    aria-label="Delete subject"
                  >
                    <Trash2 size={17} />
                  </button>
                </div>
              </div>

              <div className="mt-5 flex justify-between text-sm">
                <span className="text-slate-400">Syllabus progress</span>
                <span className="font-semibold text-violet-300">
                  {subject.progress_percentage}%
                </span>
              </div>

              <div className="h-2 bg-slate-700 rounded-full mt-2 overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-violet-500 to-blue-500 rounded-full"
                  style={{ width: `${subject.progress_percentage}%` }}
                />
              </div>

              <div className="flex justify-between text-xs text-slate-400 mt-3">
                <span>
                  {subject.completed_chapters}/{subject.total_chapters} chapters
                </span>
                <span>{subject.progress_status}</span>
              </div>

              <div className="mt-4 pt-4 border-t border-white/5 flex justify-between text-xs text-slate-400">
                <span>Weekly target: {subject.weekly_target_minutes} min</span>
                <span>Exam: {subject.exam_date || 'Not set'}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
