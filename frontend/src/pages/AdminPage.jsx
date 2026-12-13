import { useCallback, useEffect, useState } from 'react'
import { api } from '../api.js'
import EventForm from '../components/EventForm.jsx'
import Field from '../components/Field.jsx'
import Modal from '../components/Modal.jsx'
import { formatDateTime, formatPrice } from '../format.js'

export default function AdminPage() {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [form, setForm] = useState(null) // null = closed, { event } = open (event is empty when adding)
  const [seatsFor, setSeatsFor] = useState(null)
  const [seats, setSeats] = useState('10')
  const [seatsError, setSeatsError] = useState('')

  const load = useCallback(() => {
    api
      .searchEvents({})
      .then((data) => {
        setEvents(data)
        setError('')
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  useEffect(load, [load])

  function handleSaved(saved, editing) {
    setForm(null)
    setMessage(editing ? `Updated ${saved.name}.` : `Added ${saved.name}.`)
    load()
  }

  async function handleDelete(event) {
    if (!window.confirm(`Delete ${event.name}? This cannot be undone.`)) return
    setError('')
    try {
      await api.deleteEvent(event.id)
      setMessage(`Deleted ${event.name}.`)
      load()
    } catch (err) {
      setError(err.message)
    }
  }

  async function handleAddSeats(submitEvent) {
    submitEvent.preventDefault()
    setSeatsError('')
    try {
      const updated = await api.addSeats(seatsFor.id, Number(seats))
      setMessage(`${updated.name} now has ${updated.seats_available} seats.`)
      setSeatsFor(null)
      setSeats('10')
      load()
    } catch (err) {
      setSeatsError(err.message)
    }
  }

  return (
    <>
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-3xl font-bold text-slate-900">Manage events</h1>
        <button
          onClick={() => setForm({})}
          className="rounded-lg bg-indigo-600 px-4 py-2.5 font-semibold text-white hover:bg-indigo-700"
        >
          + Add event
        </button>
      </div>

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
        <p className="py-12 text-center text-slate-500">Loading events…</p>
      ) : events.length === 0 ? (
        <p className="py-12 text-center text-slate-500">No upcoming events yet. Add the first one.</p>
      ) : (
        <div className="overflow-x-auto rounded-2xl bg-white shadow-sm ring-1 ring-slate-200">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-4 py-3">Event</th>
                <th className="px-4 py-3">Code</th>
                <th className="px-4 py-3">Date</th>
                <th className="px-4 py-3">Price</th>
                <th className="px-4 py-3">Seats</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {events.map((event) => (
                <tr key={event.id}>
                  <td className="px-4 py-3">
                    <p className="font-semibold text-slate-900">{event.name}</p>
                    <p className="text-xs capitalize text-slate-500">
                      {event.category} · {event.venue}
                    </p>
                  </td>
                  <td className="px-4 py-3 font-mono text-xs">{event.code}</td>
                  <td className="px-4 py-3">{formatDateTime(event.starts_at)}</td>
                  <td className="px-4 py-3">{formatPrice(event.ticket_price)}</td>
                  <td className="px-4 py-3">{event.seats_available}</td>
                  <td className="px-4 py-3">
                    <div className="flex justify-end gap-2">
                      <button
                        onClick={() => setSeatsFor(event)}
                        className="rounded-lg border border-slate-300 px-3 py-1.5 font-medium hover:bg-slate-100"
                      >
                        + Seats
                      </button>
                      <button
                        onClick={() => setForm({ event })}
                        className="rounded-lg border border-slate-300 px-3 py-1.5 font-medium hover:bg-slate-100"
                      >
                        Edit
                      </button>
                      <button
                        onClick={() => handleDelete(event)}
                        className="rounded-lg border border-red-300 px-3 py-1.5 font-medium text-red-600 hover:bg-red-50"
                      >
                        Delete
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {form && <EventForm event={form.event} onClose={() => setForm(null)} onSaved={handleSaved} />}

      {seatsFor && (
        <Modal title={`Add seats to ${seatsFor.name}`} onClose={() => setSeatsFor(null)}>
          <form onSubmit={handleAddSeats} className="space-y-4">
            {seatsError && (
              <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
                {seatsError}
              </p>
            )}
            <p className="text-sm text-slate-500">Currently {seatsFor.seats_available} seats.</p>
            <Field
              label="Seats to add"
              id="add-seats"
              type="number"
              min={1}
              step={1}
              required
              value={seats}
              onChange={(changeEvent) => setSeats(changeEvent.target.value)}
            />
            <div className="flex gap-3">
              <button
                type="button"
                onClick={() => setSeatsFor(null)}
                className="flex-1 rounded-lg border border-slate-300 py-2.5 font-semibold text-slate-700 hover:bg-slate-100"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="flex-1 rounded-lg bg-indigo-600 py-2.5 font-semibold text-white hover:bg-indigo-700"
              >
                Add seats
              </button>
            </div>
          </form>
        </Modal>
      )}
    </>
  )
}