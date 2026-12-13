# Event Ticket Booking System

A full-stack event ticket booking app built for the Incubyte TDD kata. Users can browse and search upcoming events, book and cancel tickets, and admins can manage events and seats.

**Stack:** FastAPI + MongoDB (backend), React + Tailwind CSS + Vite (frontend), pytest and Vitest (tests).

## Features

- Register and log in with JWT token authentication
- Admin and normal user roles (admins cannot be created through the API)
- Browse upcoming events, soonest first
- Search by name, venue, category, price range and date range
- Book tickets (price saved at booking time), view "My Bookings", cancel before the event starts
- Admin screens to add, edit and delete events and to add seats
- Business rules enforced by the server: unique event codes, ticket count rules, no booking of past events, no double cancelling, no overselling

## Screenshots

| | |
|---|---|
| ![Login](docs/screenshots/01-login.png) | ![Register](docs/screenshots/02-register.png) |
| ![Events](docs/screenshots/03-events.png) | ![Search](docs/screenshots/04-search.png) |
| ![Book](docs/screenshots/05-book.png) | ![My Bookings](docs/screenshots/06-my-bookings.png) |
| ![Admin](docs/screenshots/07-admin.png) | ![Add event](docs/screenshots/08-add-event.png) |

## Run it locally

You need Python 3.11 or newer, Node 20 or newer, and a MongoDB database (local, or a free MongoDB Atlas cluster).

### Backend

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # Windows PowerShell: Copy-Item .env.example .env
```

Edit `backend/.env`:

```
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=event_booking
TEST_DATABASE_NAME=event_booking_test
JWT_SECRET_KEY=<a long random string>
CORS_ORIGINS=http://localhost:5173
```

Make a secret with `python -c "import secrets; print(secrets.token_hex(32))"`. Then start the API:

```bash
uvicorn app.main:app --reload
```

The API runs on http://localhost:8000 and its interactive docs are at http://localhost:8000/docs.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The app runs on http://localhost:5173. If your API is not on port 8000, copy `.env.example` to `.env` and set `VITE_API_URL`.

### Making an admin

Nobody can become an admin through the API, on purpose. Register a user in the app, then run this from the `backend` folder:

```bash
python -m scripts.make_admin your@email.com
```

Log out and in again, and the Admin link appears.

## Tests

```bash
cd backend && pytest --cov=app --cov-report=term-missing     # backend
cd frontend && npm test                                       # frontend
```

Backend tests run against a real MongoDB database called `event_booking_test`. It is wiped between tests and never touches your real data.

### Test report

- **Backend:** 97 tests passed. Coverage: `<<TOTAL coverage % from docs/backend-test-report.txt>>`. Full output: [docs/backend-test-report.txt](docs/backend-test-report.txt)
- **Frontend:** 9 tests passed (the API client and the login page). Full output: [docs/frontend-test-report.txt](docs/frontend-test-report.txt)

Frontend tests are optional in the assignment, so I wrote them only for the API client and the login flow. The rest of the frontend was checked by hand.

## API overview

| Method and path | Who | What it does |
|---|---|---|
| `POST /api/auth/register` | anyone | Create an account (role is always `user`) |
| `POST /api/auth/login` | anyone | Get a bearer token |
| `GET /api/auth/me` | logged in | The current user |
| `GET /api/events` | logged in | Upcoming events, soonest first |
| `GET /api/events/search` | logged in | Filter by `name`, `venue`, `category`, `min_price`, `max_price`, `date_from`, `date_to` |
| `POST /api/events` | admin | Create an event |
| `PUT /api/events/{id}` | admin | Replace an event's details |
| `DELETE /api/events/{id}` | admin | Delete an event (refused if it has bookings) |
| `POST /api/events/{id}/add-seats` | admin | Add seats |
| `POST /api/events/{id}/book` | logged in | Book tickets: `{ "tickets": 2 }` |
| `GET /api/bookings/me` | logged in | My bookings, newest first |
| `POST /api/bookings/{id}/cancel` | owner | Cancel a booking before the event starts |

## Design decisions

- **Layers:** routers handle HTTP, services hold the business rules, and one central error handler turns business errors into JSON responses.
- **Two layers of defense:** friendly checks in the services plus database rules (unique indexes, atomic updates) for races between simultaneous requests. The race conditions are simulated in tests.
- **Seats are atomic:** booking uses one update that only succeeds while enough seats remain, so the last seat cannot be sold twice. Cancelling only matches a booking that is still confirmed, so seats come back once.
- **Product decisions the assignment left open:** search and the list show upcoming events only; a price of 0 is allowed; both edges of price and date ranges are included; deleting an event with any booking is refused; someone else's booking returns 404, not 403, so ids cannot be probed.
- **Dates** are stored and returned in UTC.

## Known limitations

- Seat reservation and booking creation are two separate database writes, not a transaction. If saving the booking failed after the seats were taken, those seats would be lost. A transaction needs MongoDB running as a replica set.
- The login token is kept in `localStorage`, which a script injected into the page could read. An httpOnly cookie would be safer but needs CSRF protection.
- Prices are floats. Money should be stored in the smallest unit (paise) as an integer.
- Text search uses regular expressions without an index, which is fine for small data.
- The admin table lists upcoming events only.

## My AI Usage

### Which AI tools I used

I used **Claude (Anthropic)** in the claude.ai chat for the whole project. `<<If you used any other tool, even once, add it here and put its history in prompts/ too. Otherwise delete this line.>>` The complete, unedited conversation is in [`prompts/claude-chat.md`](prompts/claude-chat.md).

### How I used it

- **Planning and TDD steps:** I asked Claude to guide me one small step at a time (a failing test, then the minimum code, then a refactor) and to give me the commit message for each step. I wrote the stack choice and the rules from the assignment into the conversation, and decisions such as switching from PostgreSQL to MongoDB were mine.
- **Writing tests and code:** Claude drafted the tests and the code for each step. I ran every test myself, confirmed the red result before applying the green change, and committed with the co-author line. Every AI-assisted commit has a `Co-authored-by` trailer.
- **Explaining:** I asked for a simple explanation of each step so that I could explain the design in the interview.
- **Debugging:** I pasted real errors into the chat, for example a `NameError` after a refactor that left an old function name behind, a missing file, and a connection error caused by a wrong `.env`. Claude helped me find the cause.
- **Frontend:** Claude generated the React pages and components. At my request, I kept frontend tests to the API client and the login page, and checked the rest by hand.
- **Security and edge cases:** Claude suggested several cases I had not asked for, such as stopping a client from choosing its own role, escaping regular expressions in search, and the double-cancel seat bug. For the rules that already passed, I wrote characterization tests and broke the code on purpose to confirm the tests can fail.

### Reflection

`<<Write 4 to 6 sentences in your own words. Be honest. Ideas: what AI made faster (boilerplate, test cases, spotting edge cases); what you had to check yourself (code that looked right but did not match the project, files that were missing, an import left behind after a refactor); what you learned about TDD, race conditions and error handling that you can now explain; and what you would do differently next time.>>`