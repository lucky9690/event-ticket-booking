import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api.js'
import { formatDateTime, formatPrice, hasStarted } from '../format.js'

const STATUS_STYLES = {
  confirmed: 'bg-green-100 text-green-700',
  cancelled: 'bg-slate-200 text-slate-600',
}

export default function BookingsPage() {
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  const load = useCallback(() => {
    api
      .myBookings()
      .then(setBookings)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  useEffect(load, [load])

  async function handleCancel(booking) {
    if (!window.confirm(`Cancel your booking for ${booking.event_name}?`)) return
    setError('')
    try {
      await api.cancelBooking(booking.id)
      setMessage('Booking cancelled. Your tickets were returned.')
      load()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <>
      <h1 className="mb-6 text-3xl font-bold text-slate-900">My Bookings</h1>

      {message && (
        <p role="status" className="mb-4 rounded-lg bg-green-50 px-4 py-3 text-sm font-medium text-green-700">
          {message}
        </p>
      )}
      {error && (
        <p role="alert" className="mb-4 rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}
        </p>
      )}

      {loading ? (
        <p className="py-12 text-center text-slate-500">Loading your bookings…</p>
      ) : bookings.length === 0 ? (
        <div className="py-12 text-center text-slate-500">
          <p>You have no bookings yet.</p>
          <Link to="/" className="mt-3 inline-block font-semibold text-indigo-600 hover:underline">
            Browse events
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          {bookings.map((booking) => {
            const canCancel =
              booking.status === 'confirmed' &&
              booking.event_starts_at &&
              !hasStarted(booking.event_starts_at)
            return (
              <article
                key={booking.id}
                className="flex flex-col gap-4 rounded-2xl bg-white p-5 shadow-sm ring-1 ring-slate-200 sm:flex-row sm:items-center sm:justify-between"
              >
                <div className="space-y-1">
                  <div className="flex items-center gap-3">
                    <h2 className="text-lg font-semibold text-slate-900">{booking.event_name}</h2>
                    <span
                      className={`rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ${
                        STATUS_STYLES[booking.status] ?? 'bg-slate-100 text-slate-700'
                      }`}
                    >
                      {booking.status}
                    </span>
                  </div>
                  <p className="text-sm text-slate-600">
                    🗓️ {booking.event_starts_at ? formatDateTime(booking.event_starts_at) : '—'}
                  </p>
                  <p className="text-sm text-slate-600">
                    🎟️ {booking.tickets} ticket{booking.tickets > 1 ? 's' : ''} · Total{' '}
                    <span className="font-semibold text-slate-900">{formatPrice(booking.total_price)}</span>
                  </p>
                  <p className="text-xs text-slate-400">Booked on {formatDateTime(booking.booked_at)}</p>
                </div>
                {canCancel && (
                  <button
                    onClick={() => handleCancel(booking)}
                    className="rounded-lg border border-red-300 px-4 py-2 text-sm font-semibold text-red-600 hover:bg-red-50"
                  >
                    Cancel booking
                  </button>
                )}
              </article>
            )
          })}
        </div>
      )}
    </>
  )
}