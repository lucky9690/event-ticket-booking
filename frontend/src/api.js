const BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'
const TOKEN_KEY = 'token'

/** Where the login token is kept between page loads. */
export const tokenStore = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (token) => localStorage.setItem(TOKEN_KEY, token),
  clear: () => localStorage.removeItem(TOKEN_KEY),
}

/** An error from the API, with the HTTP status and a message fit to show a user. */
export class ApiError extends Error {
  constructor(status, message) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

function buildUrl(path, params = {}) {
  const query = new URLSearchParams()
  for (const [key, value] of Object.entries(params)) {
    // Keep 0 and false, but skip values the user left empty.
    if (value !== undefined && value !== null && value !== '') {
      query.set(key, value)
    }
  }
  const text = query.toString()
  return `${BASE_URL}${path}${text ? `?${text}` : ''}`
}

function readError(status, data) {
  const detail = data?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) return detail.map((item) => item.msg).join('. ')
  return `Something went wrong (${status})`
}

/** Call the API. Adds the saved token and turns failures into ApiError. */
export async function request(path, { method = 'GET', body, params } = {}) {
  const token = tokenStore.get()
  const headers = {}
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (token) headers.Authorization = `Bearer ${token}`

  let response
  try {
    response = await fetch(buildUrl(path, params), {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new ApiError(0, 'Cannot reach the server. Check your connection and try again.')
  }

  if (response.status === 204) return null
  const data = await response.json().catch(() => null)

  if (!response.ok) {
    // A saved token that is refused means the login has expired.
    if (response.status === 401 && token) {
      window.dispatchEvent(new Event('auth:expired'))
    }
    throw new ApiError(response.status, readError(response.status, data))
  }
  return data
}

export const api = {
  login: (email, password) =>
    request('/api/auth/login', { method: 'POST', body: { email, password } }),
  register: (name, email, password) =>
    request('/api/auth/register', { method: 'POST', body: { name, email, password } }),
  me: () => request('/api/auth/me'),

  searchEvents: (filters) => request('/api/events/search', { params: filters }),
  createEvent: (event) => request('/api/events', { method: 'POST', body: event }),
  updateEvent: (id, event) => request(`/api/events/${id}`, { method: 'PUT', body: event }),
  deleteEvent: (id) => request(`/api/events/${id}`, { method: 'DELETE' }),
  addSeats: (id, seats) =>
    request(`/api/events/${id}/add-seats`, { method: 'POST', body: { seats } }),

  bookEvent: (id, tickets) =>
    request(`/api/events/${id}/book`, { method: 'POST', body: { tickets } }),
  myBookings: () => request('/api/bookings/me'),
  cancelBooking: (id) => request(`/api/bookings/${id}/cancel`, { method: 'POST' }),
}
