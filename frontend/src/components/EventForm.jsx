import { useState } from 'react'
import { api } from '../api.js'
import { CATEGORIES } from '../constants.js'
import Field from './Field.jsx'
import Modal from './Modal.jsx'

// A date-time input wants local time like 2027-01-15T18:30, not a UTC string.
function toLocalInput(iso) {
  const date = new Date(iso)
  const shifted = new Date(date.getTime() - date.getTimezoneOffset() * 60000)
  return shifted.toISOString().slice(0, 16)
}

/** Add a new event, or edit an existing one when `event` is given. */
export default function EventForm({ event, onClose, onSaved }) {
  const editing = Boolean(event)
  const [form, setForm] = useState({
    code: event?.code ?? '',
    name: event?.name ?? '',
    venue: event?.venue ?? '',
    category: event?.category ?? CATEGORIES[0],
    starts_at: event ? toLocalInput(event.starts_at) : '',
    ticket_price: event?.ticket_price ?? '',
    seats_available: event?.seats_available ?? '',
  })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const update = (key) => (changeEvent) =>
    setForm((current) => ({ ...current, [key]: changeEvent.target.value }))

  async function handleSubmit(submitEvent) {
    submitEvent.preventDefault()
    setError('')
    setBusy(true)
    const body = {
      ...form,
      starts_at: new Date(form.starts_at).toISOString(),
      ticket_price: Number(form.ticket_price),
      seats_available: Number(form.seats_available),
    }
    try {
      const saved = editing ? await api.updateEvent(event.id, body) : await api.createEvent(body)
      onSaved(saved, editing)
    } catch (err) {
      setError(err.message)
      setBusy(false)
    }
  }

  return (
    <Modal title={editing ? 'Edit event' : 'Add event'} onClose={onClose}>
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && (
          <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
            {error}
          </p>
        )}
        <Field label="Event code" id="e-code" required value={form.code} onChange={update('code')} />
        <Field label="Name" id="e-name" required value={form.name} onChange={update('name')} />
        <Field label="Venue" id="e-venue" required value={form.venue} onChange={update('venue')} />
        <div>
          <label htmlFor="e-category" className="mb-1 block text-sm font-medium text-slate-700">
            Category
          </label>
          <select
            id="e-category"
            value={form.category}
            onChange={update('category')}
            className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 capitalize shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
          >
            {CATEGORIES.map((category) => (
              <option key={category} value={category}>
                {category}
              </option>
            ))}
          </select>
        </div>
        <Field
          label="Date and time"
          id="e-starts"
          type="datetime-local"
          required
          value={form.starts_at}
          onChange={update('starts_at')}
        />
        <div className="grid grid-cols-2 gap-4">
          <Field
            label="Ticket price (₹)"
            id="e-price"
            type="number"
            min={0}
            step="any"
            required
            value={form.ticket_price}
            onChange={update('ticket_price')}
          />
          <Field
            label="Seats"
            id="e-seats"
            type="number"
            min={0}
            step={1}
            required
            value={form.seats_available}
            onChange={update('seats_available')}
          />
        </div>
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
            disabled={busy}
            className="flex-1 rounded-lg bg-indigo-600 py-2.5 font-semibold text-white hover:bg-indigo-700 disabled:opacity-60"
          >
            {busy ? 'Saving…' : 'Save'}
          </button>
        </div>
      </form>
    </Modal>
  )
}