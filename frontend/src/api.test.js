import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { request, tokenStore } from './api.js'

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })

describe('request', () => {
  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn())
  })
  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('sends the JSON body and the saved token', async () => {
    tokenStore.set('abc')
    fetch.mockResolvedValue(json({ ok: true }))

    await request('/api/events', { method: 'POST', body: { name: 'Rock' } })

    const [url, options] = fetch.mock.calls[0]
    expect(url).toMatch(/\/api\/events$/)
    expect(options.method).toBe('POST')
    expect(options.headers.Authorization).toBe('Bearer abc')
    expect(JSON.parse(options.body)).toEqual({ name: 'Rock' })
  })

  it('skips empty search values but keeps zero', async () => {
    fetch.mockResolvedValue(json([]))

    await request('/api/events/search', {
      params: { name: 'rock', venue: '', min_price: 0 },
    })

    const [url] = fetch.mock.calls[0]
    expect(url).toContain('name=rock')
    expect(url).toContain('min_price=0')
    expect(url).not.toContain('venue')
  })

  it("throws the server's message when a request fails", async () => {
    fetch.mockResolvedValue(json({ detail: 'Invalid email or password' }, 401))

    await expect(
      request('/api/auth/login', { method: 'POST', body: {} }),
    ).rejects.toMatchObject({ status: 401, message: 'Invalid email or password' })
  })

  it('turns validation errors into a readable message', async () => {
    fetch.mockResolvedValue(
      json(
        { detail: [{ loc: ['body', 'tickets'], msg: 'Input should be greater than or equal to 1' }] },
        422,
      ),
    )

    await expect(request('/x', { method: 'POST', body: {} })).rejects.toThrow(
      /greater than or equal to 1/,
    )
  })

  it('returns null when the server answers 204', async () => {
    fetch.mockResolvedValue(new Response(null, { status: 204 }))

    expect(await request('/x', { method: 'DELETE' })).toBeNull()
  })

  it('explains when the server cannot be reached', async () => {
    fetch.mockRejectedValue(new TypeError('Failed to fetch'))

    await expect(request('/x')).rejects.toThrow(/reach the server/)
  })

  it('announces an expired login when a saved token is refused', async () => {
    const listener = vi.fn()
    window.addEventListener('auth:expired', listener)
    tokenStore.set('old')
    fetch.mockResolvedValue(json({ detail: 'Not authenticated' }, 401))

    await expect(request('/api/auth/me')).rejects.toThrow()

    expect(listener).toHaveBeenCalled()
    window.removeEventListener('auth:expired', listener)
  })
})