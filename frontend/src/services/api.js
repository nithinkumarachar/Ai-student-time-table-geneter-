const API_BASE = import.meta.env.VITE_API_URL ? import.meta.env.VITE_API_URL + '/api/v1' : '/api/v1'

export async function apiRequest(path, options = {}) {
  const token = localStorage.getItem('smartstudy_token')

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
  })

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    throw new Error(data.detail || 'Something went wrong')
  }

  return data
}

export const api = {
  register: (data) =>
    apiRequest('/auth/register', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  login: async (data) => {
    const result = await apiRequest('/auth/login', {
      method: 'POST',
      body: JSON.stringify(data),
    })

    localStorage.setItem('smartstudy_token', result.access_token)
    return result
  },

  logout: () => localStorage.removeItem('smartstudy_token'),

  getMe: () => apiRequest('/users/me'),

  verifyEmail: (token) =>
    apiRequest('/email/verify', {
      method: 'POST',
      body: JSON.stringify({ token }),
    }),
  resendVerification: (email) =>
    apiRequest('/email/resend', {
      method: 'POST',
      body: JSON.stringify({ email }),
    }),

  forgotPassword: (email) =>
    apiRequest('/password/forgot', {
      method: 'POST',
      body: JSON.stringify({ email }),
    }),

  resetPassword: (token, new_password) =>
    apiRequest('/password/reset', {
      method: 'POST',
      body: JSON.stringify({ token, new_password }),
    }),

  getSubjects: () => apiRequest('/personal-subjects/'),

  createSubject: (data) =>
    apiRequest('/personal-subjects/', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  updateSubject: (id, data) =>
    apiRequest(`/personal-subjects/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    }),

  deleteSubject: (id) =>
    apiRequest(`/personal-subjects/${id}`, { method: 'DELETE' }),

  getChapters: (subjectId) => apiRequest(`/personal-subjects/${subjectId}/chapters`),
  createChapter: (subjectId, data) => apiRequest(`/personal-subjects/${subjectId}/chapters`, { method: 'POST', body: JSON.stringify(data) }),
  updateChapter: (subjectId, chapterId, data) => apiRequest(`/personal-subjects/${subjectId}/chapters/${chapterId}`, { method: 'PATCH', body: JSON.stringify(data) }),
  deleteChapter: (subjectId, chapterId) => apiRequest(`/personal-subjects/${subjectId}/chapters/${chapterId}`, { method: 'DELETE' }),
  getTasks: () => apiRequest('/study-tasks/'),

  createTask: (data) =>
    apiRequest('/study-tasks/', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  updateTaskStatus: (id, status) =>
    apiRequest(`/study-tasks/${id}/status`, {
      method: 'PATCH',
      body: JSON.stringify({ status }),
    }),

  rescheduleTask: (id, daily_capacity_minutes = 120) =>
    apiRequest(`/study-tasks/${id}/reschedule`, {
      method: 'POST',
      body: JSON.stringify({ daily_capacity_minutes }),
    }),

  getAnalytics: () => apiRequest('/study-tasks/analytics'),

  getIntelligence: () => apiRequest('/study-tasks/intelligence'),

  generateStudyPlan: (days = 7, daily_minutes = 120) =>
    apiRequest('/study-plans/generate', {
      method: 'POST',
      body: JSON.stringify({ days, daily_minutes }),
    }),

  generateAndSaveStudyPlan: (days = 7, daily_minutes = 120) =>
    apiRequest('/study-plans/generate-and-save', {
      method: 'POST',
      body: JSON.stringify({ days, daily_minutes }),
    }),
}
