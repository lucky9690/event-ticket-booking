import { useEffect, useState } from 'react'
import { api } from '../api.js'
import BookDialog from '../components/BookDialog.jsx'
import EventCard from '../components/EventCard.jsx'
import Field from '../components/Field.jsx'
import { CATEGORIES } from '../constants.js'

const EMPTY_FILTERS = {
  name: '',
  venue: '',
  category: '',
  min_price: '',
  max_price: '',
  date_from: '',
  date_to: '',
}

export default function HomePage() {
  const [filters, setFilters] = useState(EMPTY_FILTERS)
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selected, setSelected] = useState(null)
  const [message, setMessage] = useState('')
  const [refreshKey, setRefreshKey] = useState(0)

  // Search as the user types, waiting a moment so we don't call the API on every key.
  useEffect(() => {
    let cancelled = false
    setLoading(true)
    const timer = setTimeout(() => {
      api
        .searchEvents(filters)
        .then((data) => {
          if (cancelled) return
          setEvents(data)
          setError('')
        })
        .catch((err) => !cancelled && setError(err.message))
        .finally(() => !cancelled && setLoading(false))
    }, 350)
    return () => {
      cancelled = true
      clearTimeout(timer)
    }
  }, [filters, refreshKey])

  // The success message disappears by itself.
  useEffect(() => {
    if (!message) return
    const timer = setTimeout(() => setMessage(''), 4000)
    return () => clearTimeout(timer)
  }, [message])

  const update = (key) => (event) =>
    setFilters((current) => ({ ...current, [key]: event.target.value }))

  function handleBooked(booking) {
    setMessage(
      `Booked ${booking.tickets} ticket${booking.tickets > 1 ? 's' : ''} for ${selected.name}!`,
    )
    setSelected(null)
    setRefreshKey((key) => key + 1) // the seat counts changed
  }

  return (
    <>
      <section className="mb-8 rounded-2xl bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-500 px-6 py-10 text-white shadow-lg">
        <h1 className="text-3xl font-bold">Find your next event</h1>
        <p className="mt-2 text-indigo-100">Concerts, conferences, sports and theatre, all in one place.</p>
      </section>

      {message && (
        <p role="status" className="mb-4 rounded-lg bg-green-50 px-4 py-3 text-sm font-medium text-green-700">
          {message}
        </p>
      )}

      <section className="mb-8 rounded-2xl bg-white p-5 shadow-sm ring-1 ring-slate-200">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Field label="Event name" id="f-name" value={filters.name} onChange={update('name')} />
          <Field label="Venue" id="f-venue" value={filters.venue} onChange={update('venue')} />
          <div>
            <label htmlFor="f-category" className="mb-1 block text-sm font-medium text-slate-700">
              Category
            </label>
            <select
              id="f-category"
              value={filters.category}
              onChange={update('category')}
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 capitalize shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
            >
              <option value="">All categories</option>
              {CATEGORIES.map((category) => (
                <option key={category} value={category}>
                  {category}
                </option>
              ))}
            </select>
          </div>
          <div className="flex items-end">
            <button
              onClick={() => setFilters(EMPTY_FILTERS)}
              className="w-full rounded-lg border border-slate-300 px-3 py-2 font-medium text-slate-700 hover:bg-slate-100"
            >
              Clear filters
            </button>
          </div>
          <Field label="Min price (₹)" id="f-min" type="number" min={0} value={filters.min_price} onChange={update('min_price')} />
          <Field label="Max price (₹)" id="f-max" type="number" min={0} value={filters.max_price} onChange={update('max_price')} />
          <Field label="From date" id="f-from" type="date" value={filters.date_from} onChange={update('date_from')} />
          <Field label="To date" id="f-to" type="date" value={filters.date_to} onChange={update('date_to')} />
        </div>
      </section>

      {error && (
        <p role="alert" className="mb-4 rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}
        </p>
      )}

      {loading ? (
        <p className="py-12 text-center text-slate-500">Loading events…</p>
      ) : events.length === 0 ? (
        <p className="py-12 text-center text-slate-500">No upcoming events match your search.</p>
      ) : (
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {events.map((event) => (
            <EventCard key={event.id} event={event} onBook={setSelected} />
          ))}
        </div>
      )}

      {selected && (
        <BookDialog event={selected} onClose={() => setSelected(null)} onBooked={handleBooked} />
      )}
    </>
  )
}