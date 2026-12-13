import { Navigate } from 'react-router-dom'
import { useAuth } from '../auth.jsx'

/** Shows the page only to logged-in users and sends everyone else to the login page. */
export default function ProtectedRoute({ children }) {
  const { user, loading } = useAuth()

  if (loading) return <p className="p-8 text-center text-slate-500">Loading…</p>
  if (!user) return <Navigate to="/login" replace />
  return children
}