import { useEffect, useState } from 'react'
import { api } from '../api.js'
import { formatPrice } from '../format.js'
import Field from './Field.jsx'

/** A pop-up where the user chooses how many tickets to book. */
export default function BookDialog({ event, onClose, onBooked }) {
  const [tickets, setTickets] = useState('1')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const count = Number(tickets)
  const valid = Number.isInteger(count) && count >= 1 && count <= event.seats_available

  // Escape closes the dialog.
  useEffect(() => {
    const onKey = (keyEvent) => keyEvent.key === 'Escape' && onClose()
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [onClose])

  async function handleSubmit(formEvent) {
    formEvent.preventDefault()
    if (!valid) return
    setError('')
    setBusy(true)
    try {
      onBooked(await api.bookEvent(event.id, count))
    } catch (err) {
      setError(err.message)
      setBusy(false)
    }
  }

  return (
    <div
      className="fixed inset-0 z-20 flex items-center justify-center bg-slate-900/60 px-4"
      onClick={onClose}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-label={`Book tickets for ${event.name}`}
        className="w-full max-w-sm rounded-2xl bg-white p-6 shadow-2xl"
        onClick={(clickEvent) => clickEvent.stopPropagation()}
      >
        <h2 className="text-xl font-bold text-slate-900">{event.name}</h2>
        <p className="mt-1 text-sm text-slate-500">
          {formatPrice(event.ticket_price)} per ticket · {event.seats_available} seats left
        </p>
        <form onSubmit={handleSubmit} className="mt-5 space-y-4">
          {error && (
            <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
              {error}
            </p>
          )}
          <Field
            label="Number of tickets"
            id="tickets"
            type="number"
            min={1}
            max={event.seats_available}
            step={1}
            required
            value={tickets}
            onChange={(changeEvent) => setTickets(changeEvent.target.value)}
          />
          <p className="flex justify-between text-sm">
            <span className="text-slate-600">Total</span>
            <span className="font-bold text-slate-900">
              {valid ? formatPrice(count * event.ticket_price) : '—'}
            </span>
          </p>
          <div className="flex gap-3">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 rounded-lg border border-slate-300 py-2.5 font-semibold text-slate-700 hover:bg-slate-100"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={!valid || busy}
              className="flex-1 rounded-lg bg-indigo-600 py-2.5 font-semibold text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-300"
            >
              {busy ? 'Booking…' : 'Confirm'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}