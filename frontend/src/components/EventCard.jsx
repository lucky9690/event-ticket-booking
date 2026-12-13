import { CATEGORY_STYLES } from '../constants.js'
import { formatDateTime, formatPrice, hasStarted } from '../format.js'

export default function EventCard({ event, onBook }) {
  const started = hasStarted(event.starts_at)
  const soldOut = event.seats_available <= 0
  const badge = CATEGORY_STYLES[event.category?.toLowerCase()] ?? 'bg-slate-100 text-slate-700'

  let buttonLabel = 'Book tickets'
  if (started) buttonLabel = 'Already started'
  else if (soldOut) buttonLabel = 'Sold out'

  return (
    <article className="flex flex-col overflow-hidden rounded-2xl bg-white shadow-sm ring-1 ring-slate-200 transition hover:shadow-md">
      <div className="h-2 bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500" />
      <div className="flex flex-1 flex-col gap-3 p-5">
        <div className="flex items-start justify-between gap-2">
          <h3 className="text-lg font-semibold leading-tight text-slate-900">{event.name}</h3>
          <span className={`shrink-0 rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ${badge}`}>
            {event.category}
          </span>
        </div>
        <p className="text-sm text-slate-600">📍 {event.venue}</p>
        <p className="text-sm text-slate-600">🗓️ {formatDateTime(event.starts_at)}</p>
        <div className="mt-auto flex items-end justify-between pt-2">
          <div>
            <p className="text-xl font-bold text-slate-900">{formatPrice(event.ticket_price)}</p>
            <p className={`text-xs font-medium ${event.seats_available <= 10 ? 'text-orange-600' : 'text-slate-500'}`}>
              {soldOut ? 'No seats left' : `${event.seats_available} seats left`}
            </p>
          </div>
          <button
            onClick={() => onBook(event)}
            disabled={started || soldOut}
            className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-300"
          >
            {buttonLabel}
          </button>
        </div>
      </div>
    </article>
  )
}