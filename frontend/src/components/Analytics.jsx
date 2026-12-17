import {
  BarChart, Bar, XAxis, YAxis, Tooltip,
  ResponsiveContainer, CartesianGrid
} from 'recharts'
import {
  Clock, CheckCircle2, AlertTriangle,
  BookOpen, TrendingUp, BrainCircuit
} from 'lucide-react'

export default function Analytics({ analytics, intelligence }) {
  if (!analytics || !intelligence) {
    return (
      <div className="rounded-2xl bg-[#111729] border border-white/5 p-6 text-slate-400">
        Loading your study analytics...
      </div>
    )
  }

  const total = analytics.total_tasks || 0
  const completed = analytics.completed_tasks || 0
  const missed = analytics.missed_tasks || 0
  const planned = analytics.planned_tasks || 0
  const subjects = analytics.subjects || []
  const recommendations = intelligence.recommendations || []
  const subjectInsights = intelligence.subjects || []

  const riskBySubject = Object.fromEntries(
    subjectInsights.map(item => [item.subject_id, item])
  )

  const cards = [
    {
      label: 'Study hours',
      value: `${analytics.completed_study_hours || 0}h`,
      detail: 'Recorded completed study time',
      Icon: Clock,
    },
    {
      label: 'Tasks completed',
      value: `${completed}/${total}`,
      detail: `${analytics.completion_rate || 0}% completion rate`,
      Icon: CheckCircle2,
    },
    {
      label: 'Missed tasks',
      value: missed,
      detail: `${intelligence.missed_rate || 0}% of recorded tasks`,
      Icon: AlertTriangle,
    },
    {
      label: 'Subjects tracked',
      value: subjects.length,
      detail: 'Your saved study subjects',
      Icon: BookOpen,
    },
  ]

  return (
    <div className="space-y-6">

      <section className="grid grid-cols-2 xl:grid-cols-4 gap-3">
        {cards.map(({ label, value, detail, Icon }) => (
          <div key={label} className="rounded-2xl bg-[#111729] border border-white/5 p-4 md:p-5">
            <div className="flex items-center justify-between mb-4">
              <span className="text-sm text-slate-400">{label}</span>
              <Icon size={19} className="text-violet-400" />
            </div>
            <p className="text-2xl font-bold">{value}</p>
            <p className="text-xs text-slate-500 mt-2">{detail}</p>
          </div>
        ))}
      </section>

      <section className="grid grid-cols-1 xl:grid-cols-3 gap-5">
        <div className="xl:col-span-2 rounded-2xl bg-[#111729] border border-white/5 p-5">
          <h3 className="font-bold">Weekly study activity</h3>
          <p className="text-xs text-slate-500 mt-1 mb-5">
            Actual completed study time, based on recorded sessions
          </p>

          {analytics.weekly_study_activity?.length ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={analytics.weekly_study_activity}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#273249" />
                  <XAxis dataKey="day" stroke="#94a3b8" />
                  <YAxis stroke="#94a3b8" />
                  <Tooltip
                    contentStyle={{ background: '#111729', border: '1px solid #334155' }}
                    formatter={value => [`${value} hours`, 'Study time']}
                  />
                  <Bar dataKey="hours" fill="#8b5cf6" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <p className="text-sm text-slate-500 py-12 text-center">
              No weekly study activity available yet.
            </p>
          )}
        </div>

        <div className="rounded-2xl bg-[#111729] border border-white/5 p-5">
          <h3 className="font-bold">Task status</h3>
          <p className="text-xs text-slate-500 mt-1 mb-5">
            Your recorded study tasks
          </p>
          {[
            ['Completed', completed, 'bg-emerald-400'],
            ['Planned', planned, 'bg-blue-400'],
            ['Missed', missed, 'bg-rose-400'],
          ].map(([label, value, color]) => (
            <div key={label} className="mb-5">
              <div className="flex justify-between text-sm mb-2">
                <span className="text-slate-300">{label}</span>
                <span className="font-semibold">{value}</span>
              </div>
              <div className="h-2 rounded-full bg-slate-800 overflow-hidden">
                <div
                  className={`h-full ${color} rounded-full`}
                  style={{ width: `${total ? value / total * 100 : 0}%` }}
                />
              </div>
            </div>
          ))}
          {!total && (
            <p className="text-xs text-slate-500 mt-3">
              Create study tasks to start tracking progress.
            </p>
          )}
        </div>
      </section>

      <section className="rounded-2xl bg-[#111729] border border-white/5 p-5">
        <div className="flex items-center gap-2 mb-1">
          <TrendingUp className="text-violet-400" size={20} />
          <h3 className="font-bold">Subject-wise progress</h3>
        </div>
        <p className="text-xs text-slate-500 mb-5">
          Completion and syllabus progress from your recorded study data
        </p>

        {subjects.length ? (
          <div className="space-y-5">
            {subjects.map(subject => {
              const insight = riskBySubject[subject.subject_id]
              return (
                <div key={subject.subject_id}>
                  <div className="flex flex-wrap justify-between gap-2 mb-2">
                    <span className="font-medium text-sm">{subject.subject}</span>
                    <span className="text-xs text-slate-400">
                      {subject.completion_rate}% task completion
                    </span>
                  </div>
                  <div className="h-2 rounded-full bg-slate-800 overflow-hidden">
                    <div
                      className="h-full bg-violet-500 rounded-full"
                      style={{ width: `${subject.completion_rate}%` }}
                    />
                  </div>
                  <div className="flex flex-wrap justify-between gap-2 mt-2 text-xs text-slate-500">
                    <span>
                      Syllabus: {subject.syllabus_progress}%
                    </span>
                    <span>
                      {subject.completed_tasks}/{subject.total_tasks} tasks completed
                    </span>
                    <span>
                      {subject.missed_tasks} missed
                    </span>
                    {insight && (
                      <span className={
                        insight.risk_level === 'high'
                          ? 'text-rose-400'
                          : insight.risk_level === 'moderate'
                            ? 'text-amber-400'
                            : 'text-emerald-400'
                      }>
                        {insight.risk_level} planning risk
                      </span>
                    )}
                  </div>
                </div>
              )
            })}
          </div>
        ) : (
          <p className="text-sm text-slate-500 py-8 text-center">
            Add subjects and study tasks to see subject-wise progress.
          </p>
        )}
      </section>

      <section className="rounded-2xl bg-[#111729] border border-white/5 p-5">
        <div className="flex items-center gap-2 mb-1">
          <BrainCircuit className="text-violet-400" size={20} />
          <h3 className="font-bold">Smart study recommendations</h3>
        </div>
        <p className="text-xs text-slate-500 mb-5">
          Recommendations generated from your study activity, syllabus and exam dates
        </p>

        {recommendations.length ? (
          <div className="space-y-3">
            {recommendations.map((item, index) => (
              <div key={`${item.type}-${index}`} className="rounded-xl bg-[#171f33] border border-white/5 p-4">
                <div className="flex flex-wrap justify-between gap-2">
                  <h4 className="font-semibold text-sm">{item.title}</h4>
                  <span className={`text-xs ${
                    item.severity === 'high'
                      ? 'text-rose-400'
                      : item.severity === 'warning'
                        ? 'text-amber-400'
                        : 'text-blue-400'
                  }`}>
                    {item.severity}
                  </span>
                </div>
                <p className="text-sm text-slate-400 mt-2">{item.message}</p>
                <p className="text-xs text-violet-300 mt-3">
                  Suggested action: {item.action}
                </p>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-sm text-slate-500 py-6 text-center">
            No recommendations yet. Keep recording your study activity to receive personalized guidance.
          </p>
        )}
      </section>
    </div>
  )
}
