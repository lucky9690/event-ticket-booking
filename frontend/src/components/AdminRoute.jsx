import { Navigate } from 'react-router-dom'
import { useAuth } from '../auth.jsx'

/** Shows the page only to admins. Everyone else goes back to the events page. */
export default function AdminRoute({ children }) {
  const { user } = useAuth()

  if (user?.role !== 'admin') return <Navigate to="/" replace />
  return children
}