import { useState } from 'react'
import { api } from './services/api'
import { BrainCircuit, Mail, Lock, User, ShieldCheck } from 'lucide-react'

export default function Auth({ onAuthenticated }) {
  const [mode, setMode] = useState('login')
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [token, setToken] = useState('')
  const [devToken, setDevToken] = useState('')
  const [resetToken, setResetToken] = useState('')
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')
    setMessage('')
    setLoading(true)

    try {
      if (mode === 'register') {
        await api.register({
          full_name: name,
          email,
          password,
        })

        const result = await api.resendVerification(email)
        setDevToken(result.development_verification_token || '')
        setMode('verify')
        setMessage('Account created. Verify your email to continue.')
      } else if (mode === 'verify') {
        await api.verifyEmail(token)
        setMode('login')
        setMessage('Email verified successfully. You can now log in.')
      } else if (mode === 'forgot') {
        const result = await api.forgotPassword(email)
        setResetToken(result.development_reset_token || '')
        setMode('reset')
        setMessage(
          result.development_reset_token
            ? 'Development reset token generated. Use it below to continue.'
            : 'If the account exists, reset instructions will be sent.'
        )
      } else if (mode === 'reset') {
        await api.resetPassword(token, password)
        setMode('login')
        setPassword('')
        setToken('')
        setResetToken('')
        setMessage('Password reset successfully. Log in with your new password.')
      } else {
        await api.login({ email, password })
        onAuthenticated()
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const inputClass =
    'w-full bg-[#171f33] border border-white/10 rounded-xl py-3 pl-11 pr-4 text-white outline-none focus:border-violet-500'

  return (
    <div className="min-h-screen bg-[#080b16] text-white flex items-center justify-center p-5">
      <div className="w-full max-w-md bg-[#0d1222] border border-white/10 rounded-3xl p-7 shadow-2xl">
        <div className="flex items-center gap-3 mb-8">
          <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-violet-600 to-blue-500 flex items-center justify-center">
            <BrainCircuit size={27} />
          </div>
          <div>
            <h1 className="text-xl font-bold">SmartStudy AI</h1>
            <p className="text-xs text-violet-300">PRO · STUDENT WORKSPACE</p>
          </div>
        </div>

        <h2 className="text-2xl font-bold mb-2">
          {mode === 'register' ? 'Create your account' :
           mode === 'verify' ? 'Verify your email' : 'Welcome back'}
        </h2>

        <p className="text-sm text-slate-400 mb-6">
          {mode === 'verify'
            ? 'Enter the verification token to activate your account.'
            : mode === 'forgot'
            ? 'Enter your registered email to request a password reset.'
            : mode === 'reset'
            ? 'Enter your reset token and choose a new password.'
            : 'Your personal space to plan, learn and grow.'}
        </p>

        <form onSubmit={handleSubmit} className="space-y-4">
          {mode === 'register' && (
            <div className="relative">
              <User className="absolute left-3 top-3.5 text-slate-400" size={18} />
              <input
                className={inputClass}
                placeholder="Full name"
                value={name}
                onChange={e => setName(e.target.value)}
                minLength={2}
                required
              />
            </div>
          )}

          {['login', 'register', 'forgot'].includes(mode) && (
            <>
              <div className="relative">
                <Mail className="absolute left-3 top-3.5 text-slate-400" size={18} />
                <input
                  className={inputClass}
                  type="email"
                  placeholder="Email address"
                  value={email}
                  onChange={e => setEmail(e.target.value)}
                  required
                />
              </div>

              {mode !== 'forgot' && (
                <div className="relative">
                  <Lock className="absolute left-3 top-3.5 text-slate-400" size={18} />
                  <input
                    className={inputClass}
                    type="password"
                    placeholder="Password (minimum 8 characters)"
                    value={password}
                    onChange={e => setPassword(e.target.value)}
                    minLength={8}
                    required
                  />
                </div>
              )}
            </>
          )}

          {['verify', 'reset'].includes(mode) && (
            <div className="relative">
              <ShieldCheck className="absolute left-3 top-3.5 text-slate-400" size={18} />
              <input
                className={inputClass}
                placeholder={mode === 'verify' ? 'Verification token' : 'Password reset token'}
                value={token}
                onChange={e => setToken(e.target.value)}
                minLength={20}
                required
              />
            </div>
          )}

          {mode === 'reset' && (
            <div className="relative">
              <Lock className="absolute left-3 top-3.5 text-slate-400" size={18} />
              <input
                className={inputClass}
                type="password"
                placeholder="New password (minimum 8 characters)"
                value={password}
                onChange={e => setPassword(e.target.value)}
                minLength={8}
                required
              />
            </div>
          )}

          {devToken && mode === 'verify' && (
            <div className="rounded-xl bg-violet-500/10 border border-violet-500/20 p-3">
              <p className="text-xs text-violet-300 mb-2">
                Development verification token
              </p>
              <p className="text-xs break-all select-all">{devToken}</p>
              <button
                type="button"
                onClick={() => setToken(devToken)}
                className="text-xs text-white mt-2 underline"
              >
                Use this token
              </button>
            </div>
          )}

          {resetToken && mode === 'reset' && (
            <div className="rounded-xl bg-violet-500/10 border border-violet-500/20 p-3">
              <p className="text-xs text-violet-300 mb-2">Development reset token</p>
              <p className="text-xs break-all select-all">{resetToken}</p>
              <button
                type="button"
                onClick={() => setToken(resetToken)}
                className="text-xs text-white mt-2 underline"
              >
                Use this token
              </button>
            </div>
          )}

          {error && (
            <p className="text-sm text-red-400">{error}</p>
          )}

          {message && (
            <p className="text-sm text-emerald-400">{message}</p>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-gradient-to-r from-violet-600 to-blue-600 rounded-xl py-3 font-semibold disabled:opacity-50"
          >
            {loading ? 'Please wait...' :
             mode === 'register' ? 'Create account' :
             mode === 'verify' ? 'Verify email' :
             mode === 'forgot' ? 'Request reset token' :
             mode === 'reset' ? 'Reset password' : 'Log in'}
          </button>
        </form>

        {mode === 'login' && (
          <button
            type="button"
            onClick={() => {
              setMode('forgot')
              setError('')
              setMessage('')
              setPassword('')
            }}
            className="text-sm text-violet-300 mt-4 w-full text-right"
          >
            Forgot Password?
          </button>
        )}

        {['login', 'register'].includes(mode) && (
          <p className="text-center text-sm text-slate-400 mt-6">
            {mode === 'login' ? "New student? " : 'Already registered? '}
            <button
              onClick={() => {
                setMode(mode === 'login' ? 'register' : 'login')
                setError('')
                setMessage('')
              }}
              className="text-violet-300 font-semibold"
            >
              {mode === 'login' ? 'Create account' : 'Log in'}
            </button>
          </p>
        )}

        {['verify', 'forgot', 'reset'].includes(mode) && (
          <button
            onClick={() => {
              setMode('login')
              setError('')
              setMessage('')
            }}
            className="text-sm text-violet-300 mt-5 w-full"
          >
            Back to login
          </button>
        )}
      </div>
    </div>
  )
}
