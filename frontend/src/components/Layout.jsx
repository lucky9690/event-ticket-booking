import { Outlet } from 'react-router-dom'
import Navbar from './Navbar.jsx'

/** The navigation bar plus the page that belongs to the current address. */
export default function Layout() {
  return (
    <>
      <Navbar />
      <main className="mx-auto max-w-6xl px-4 py-8">
        <Outlet />
      </main>
    </>
  )
}