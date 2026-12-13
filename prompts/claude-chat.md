PDF

This is my Incubyte assessment. Help me build it step by step using TDD. I will use FastAPI, PostgreSQL, React and Tailwind. Give me one small step at a time: first only a failing test (red), then only the code to make it pass (green), then a refactor. Tell me the exact commit message each time, including the AI co-author line. Explain each step in simple English so I can explain it in my interview.

Let's start. First a one-time setup (no test code yet), then the first Red step.

Step 0: Project setup

In PowerShell:

powershell
cd C:\Users\[REDACTED]\event-ticket-booking
mkdir backend
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install fastapi "uvicorn[standard]" pytest httpx
pip freeze > requirements.txt
mkdir app, tests
New-Item app\__init__.py, tests\__init__.py -ItemType File

Create backend\pytest.ini so pytest can find the app package:

ini
[pytest]
pythonpath = .
testpaths = tests

Create .gitignore in the repo root:

.venv/
__pycache__/
.pytest_cache/
.env
node_modules/

Commit:

powershell
git add .
git commit -m "chore: set up FastAPI backend skeleton with pytest" -m "Created the backend folder, virtual environment, dependencies and pytest config. Used an AI assistant to suggest the folder layout." -m "Co-authored-by: Claude <noreply@anthropic.com>"

Your first commit must be dated after you received the assessment, because they reject reused repos. If this repo already has older commits from before that, start a fresh one.

Step 1: RED, health check test

Create backend\tests\test_health.py:

python
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check_returns_ok():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

Run it:

powershell
pytest

It should fail with ModuleNotFoundError: No module named 'app.main'. That is correct. We wrote the test first, and the app doesn't exist yet.

Commit:

powershell
git add .
git commit -m "test: add failing test for health check endpoint" -m "RED: GET /api/health should return 200 with status ok. It fails because the FastAPI app does not exist yet. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"

How to explain it in the interview: "In TDD I first write a test that describes what I want. I run it and watch it fail, so I know the test really checks something. A test that has never failed can't be trusted. I started with a health check because it's the smallest possible behavior. It proves my test setup works before I test real business rules."

Run pytest, then send me the output (or just say "red done") and I'll give you Step 1 Green, the minimum code to make it pass.

Your Red commit is on GitHub with Claude shown as co-author, so the trailer works.

Step 1: GREEN, make the test pass

Create backend\app\main.py with only enough code to pass the test:

python
from fastapi import FastAPI

app = FastAPI(title="Event Ticket Booking API")


@app.get("/api/health")
def health_check():
    return {"status": "ok"}

Run it:

powershell
pytest

You should see 1 passed.

Commit and push:

powershell
git add .
git commit -m "feat: add health check endpoint" -m "GREEN: created the FastAPI app with GET /api/health returning status ok. This is the minimum code needed to make the failing test pass. Used an AI assistant to write the endpoint." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview: "Green means I write the smallest amount of code that makes the failing test pass, and nothing more. I don't add a database or authentication yet, because no test needs them. This keeps me from writing code I can't prove works."

Run pytest and tell me whether it says 1 passed. Then I'll give you the Refactor step for this feature. It may be small, since there isn't much code yet, but I'll show you how to decide whether anything needs cleaning.

yes 1 passed next

Step 1: REFACTOR, clean up without changing behavior

The test is green, so now we improve the structure. Right now the route lives directly in main.py. Later we'll have auth, events and bookings, and main.py would turn into a huge file. So we give each feature its own router file.

Create the folder and files:

powershell
mkdir app\routers
New-Item app\routers\__init__.py -ItemType File

Create backend\app\routers\health.py:

python
from fastapi import APIRouter

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health_check() -> dict[str, str]:
    """Report that the API is up and running."""
    return {"status": "ok"}

Replace backend\app\main.py with:

python
from fastapi import FastAPI

from app.routers import health


def create_app() -> FastAPI:
    """Build the FastAPI application and register all routers."""
    application = FastAPI(title="Event Ticket Booking API")
    application.include_router(health.router)
    return application


app = create_app()

You don't change the test file. Run:

powershell
pytest

It must still say 1 passed. If it does, the refactor is safe.

Commit and push:

powershell
git add .
git commit -m "refactor: move health check into its own router" -m "REFACTOR: split the endpoint into app/routers/health.py and added a create_app() factory in main.py. Behavior is unchanged and the test still passes. Used an AI assistant to suggest the router structure." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview: "Refactor means changing the structure of the code without changing what it does. The passing test is my safety net, so I know I didn't break anything. I used the Single Responsibility Principle: each router file handles one feature, and main.py only wires things together. The create_app() function also makes the app easy to configure differently for tests later."

You've now done one full Red-Green-Refactor cycle. Your commit history already shows the pattern they want to see.

Next feature: user registration (POST /api/auth/register). That needs a database, so before the Red step I need to know one thing: do you already have PostgreSQL installed and running on your Windows machine?

yes

Step 2: Database setup (a chore step, no feature test yet)

Before we can test registration we need somewhere to store users. This step only connects the app to PostgreSQL. We use two databases: one for the app and one for tests, so tests never touch your real data.

1. Create both databases (replace the password when asked):

powershell
psql -U postgres -c "CREATE DATABASE event_booking;"
psql -U postgres -c "CREATE DATABASE event_booking_test;"

If psql isn't recognised in PowerShell, create the two databases in pgAdmin instead.

2. Install the libraries (from the backend folder with the venv active):

powershell
pip install sqlalchemy psycopg2-binary pydantic-settings
pip freeze > requirements.txt

3. Create backend\.env. It is already in .gitignore, so your password is never pushed:

DATABASE_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/event_booking
TEST_DATABASE_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/event_booking_test

If your password has special characters like @ or #, they must be URL-encoded (for example @ becomes %40).

4. Create backend\.env.example. This one is committed, so anyone cloning your repo knows what to set:

DATABASE_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/event_booking
TEST_DATABASE_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/event_booking_test

5. Create backend\app\config.py:

python
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings, loaded from environment variables or the .env file."""

    database_url: str
    test_database_url: str

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()

6. Create backend\app\database.py:

python
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """Parent class for all database models."""


def get_db():
    """Give each request its own database session and always close it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

7. Check it works. Run these from the backend folder:

powershell
pytest
python -c "from sqlalchemy import text; from app.database import engine; print(engine.connect().execute(text('SELECT 1')).scalar())"

You should see 1 passed, then 1 printed. If the second command errors, send me the message and we'll fix it before committing.

8. Commit and push:

powershell
git add .
git commit -m "chore: add PostgreSQL connection with SQLAlchemy" -m "Added settings loaded from .env, the database engine, session factory, Base class and a get_db dependency. Added .env.example so others know which variables to set. Used an AI assistant to suggest the configuration layout." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The assignment says an in-memory database is not enough, so I use real PostgreSQL even for tests."
"I keep a separate test database so running tests can wipe tables safely without touching development data."
"Secrets like the password live in .env, which is git-ignored. I commit .env.example instead so the setup is documented."
"get_db is a FastAPI dependency. Every request gets its own session, and it is closed even if an error happens. In tests I can swap it for a test-database session."

Tell me when the connection check prints 1, and say "next". Then we start Step 3 RED: the first failing test for POST /api/auth/register, including the test fixture that creates and cleans the test tables.

.venv) PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend> pytest ===================== test session starts ====================== platform win32 -- Python 3.13.3, pytest-9.2.0, pluggy-1.7.0 rootdir: C:\Users\[REDACTED]\Downloads\event-tic
PASTED

The error is not a bug in your code. The traceback ends with password authentication failed for user "postgres", which means PostgreSQL rejected the password in your .env file. Your app reached the server (so it is running), but the password it sent was wrong. Your pytest run is fine: 1 passed. The warning about httpx is harmless.

Fix it

1. Check the password directly with psql. Use the password you chose when you installed PostgreSQL:

powershell
psql -U postgres -h localhost -c "\l"
If this works, it lists your databases. Check that event_booking and event_booking_test are both there. If not, create them again with the CREATE DATABASE commands from the last step. The password you typed here is the one that belongs in .env.
If it says authentication failed too, you have the wrong password, so see step 3.

2. Check your .env file in backend\:

It must contain your real password, not the text YOUR_PASSWORD.
It has no quotes and no spaces around =.
If the password contains special characters like @ # : / %, URL-encode it. This prints the safe version:
powershell
python -c "from urllib.parse import quote_plus; print(quote_plus('your-real-password'))"

Put the printed result in both URLs. Do this in both lines, DATABASE_URL and TEST_DATABASE_URL.

3. If you forgot the password, reset it. Open PowerShell as Administrator, then:

Open C:\Program Files\PostgreSQL\<version>\data\pg_hba.conf in Notepad. In the lines for 127.0.0.1/32 and ::1/128, change scram-sha-256 to trust.
Restart the service. Check its exact name with Get-Service *postgres*, then run Restart-Service <that name>.
Run psql -U postgres -h localhost, then inside it: ALTER USER postgres PASSWORD 'newpassword'; and exit with \q.
Change trust back to scram-sha-256 in pg_hba.conf and restart the service again. Do not skip this step, because trust lets anyone on your machine in without a password.
Update your .env with the new password.

4. Run the check again:

powershell
python -c "from sqlalchemy import text; from app.database import engine; print(engine.connect().execute(text('SELECT 1')).scalar())"

It should print 1.

Don't commit yet. Once it prints 1, run the commit and push commands from my last message. Then say "next" and we'll start the registration feature.

DATABASE_URL="postgresql://postgres.[REDACTED]:[REDACTED]@[REDACTED-HOST]:5432/postgres"

That is a Supabase connection string, so you're using a hosted database instead of the local PostgreSQL I assumed. It can work, but there are three things to fix before the next step.

1. Never run tests against it. Starting with the registration feature, our test fixture creates and drops tables to keep tests clean. If TEST_DATABASE_URL pointed at this Supabase database, tests would wipe your real data. Tests need their own separate database.

2. Your .env is incomplete. app/config.py requires both DATABASE_URL and TEST_DATABASE_URL. With only one line, the app fails with a "Field required" error.

3. Check the password. If password is your real Supabase password, change it in the Supabase dashboard (Project Settings, then Database), and don't paste real credentials into chats. If it was just a placeholder, ignore this. Your .env is git-ignored, so it won't be pushed.

What I recommend

Use your local PostgreSQL for both databases while developing. Tests run faster without the internet, and nothing can touch real data. You switch to Supabase only when you deploy (the optional "brownie points" part), by changing one line.

dotenv
DATABASE_URL=postgresql+psycopg2://postgres:LOCAL_PASSWORD@localhost:5432/event_booking
TEST_DATABASE_URL=postgresql+psycopg2://postgres:LOCAL_PASSWORD@localhost:5432/event_booking_test

# For deployment later (keep it commented out for now):
# DATABASE_URL=postgresql+psycopg2://postgres.[REDACTED]:[REDACTED]@[REDACTED-HOST]:5432/postgres

The +psycopg2 part is optional, since SQLAlchemy picks that driver by default, but being explicit avoids surprises. Quotes around the value are fine too.

That means the local password error from before still needs fixing. Use steps 1 to 3 from my last message to find or reset your local postgres password.

If you'd rather use Supabase for the app now, that's fine. You still need a second, separate database for tests, so keep the local one for that and put the Supabase URL in DATABASE_URL.

Then run the SELECT 1 check again. Once it prints 1, commit and push the database setup, and say "next".

(.venv) PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend> pytest ===================== test session starts ====================== platform win32 -- Python 3.13.3, pytest-9.2.0, pluggy-1.7.0 rootdir: C:\Users\[REDACTED]\Downloads\event-ti
PASTED

i update the password of actual supabase but also through error

Look at the error again: it still says connection to server at "localhost" ... user "postgres". Your app is not using the Supabase URL at all. It is still using the old local URL. Changing the Supabase password can't fix this, because the app never contacts Supabase.

Two things can cause this.

1. A Windows environment variable overrides .env. If DATABASE_URL was ever set in PowerShell or Windows, it wins over the .env file. Check:

powershell
echo $env:DATABASE_URL
echo $env:TEST_DATABASE_URL

If either prints anything, remove it for this session and check again:

powershell
Remove-Item Env:DATABASE_URL -ErrorAction SilentlyContinue
Remove-Item Env:TEST_DATABASE_URL -ErrorAction SilentlyContinue

2. You edited a different .env file. Your terminal is in C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend. The app only reads the .env in the folder where you run it. Check that the file exists there and see what the app actually loads, without printing the password:

powershell
dir .env
python -c "from app.config import settings; from sqlalchemy.engine import make_url; u = make_url(settings.database_url); print(u.host, u.username, u.database)"
If it prints localhost postgres event_booking, the app is reading the old values. Fix the cause from point 1 or 2, and make sure you saved .env after editing it.
If it prints [REDACTED-HOST] postgres.[REDACTED] postgres, the app is reading the new URL, and the SELECT 1 check will now talk to Supabase.

Also make sure .env has both lines, because config.py needs TEST_DATABASE_URL as well. For now you can set the test URL to the same local value as before, since we won't run any test against the database until the next step.

If you stay with Supabase and the password contains characters like @ # / : %, encode it first or the URL will break:

powershell
python -c "from urllib.parse import quote_plus; print(quote_plus('your-new-password'))"

Run the print(u.host, ...) command and tell me what it prints. Then we'll know which case you're in.

(.venv) PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend>
 dir .env

    Directory: 
C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend

Mode                 LastWriteTime         Length Name
----                 -------------         ------ ----
-a---          12-12-2026    03:41            182 .env

(.venv) PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend>
 python -c "from app.config import settings; from sqlalchemy.engine import make_url; u = make_url(settings.database_url); print(u.host, u.username, u.database)"
localhost postgres event_booking
(.venv) PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend>

The app is reading localhost postgres event_booking, so it is still using the old local URL. The .env is 182 bytes, which is about the size of two local URLs, so I think your Supabase edit never reached this file. There are two likely reasons.

1. You have two copies of the project. Your terminal is in C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend. Earlier we worked in C:\Users\[REDACTED]\event-ticket-booking. If you edited the .env in the other folder, this one never changed. Check:

powershell
dir C:\Users\[REDACTED]\event-ticket-booking\backend\.env

If it exists there, that's probably the one you edited. Pick one folder to keep working in. Your GitHub repo is the source of truth, so the easiest fix is to edit the .env in the folder your terminal is in now.

2. The file you edited wasn't saved, or it was saved under another name such as .env.txt. Notepad does this by default. Check what is really in the file, with passwords hidden:

powershell
Get-Content .env | ForEach-Object { $_ -replace ':[^:@/]+@', ':****@' }
dir .env*

This should show two lines, DATABASE_URL=... and TEST_DATABASE_URL=..., and only the real .env file, with no .env.txt.

Also run the environment variable check from my last message and tell me what it prints:

powershell
echo $env:DATABASE_URL

If that prints something, it overrides your .env file, and the Remove-Item commands I gave earlier will clear it.

What .env should contain

For now, use this shape. Replace each placeholder with the real password, URL-encoded if it has special characters:

dotenv
DATABASE_URL=postgresql+psycopg2://postgres.[REDACTED]:[REDACTED]@[REDACTED-HOST]:5432/postgres
TEST_DATABASE_URL=postgresql+psycopg2://postgres:LOCAL_PASSWORD@localhost:5432/event_booking_test

Save it, then run the check that prints the host again. This time it should print [REDACTED-HOST].

One thing to fix before the registration step: the test database must be a separate database, and it must work. Your local postgres password also failed earlier, so you will still need to reset it (steps 1 to 3 from two messages ago). The alternative is to create a second, free Supabase project just for tests. Tell me which you prefer once the Supabase connection works.

change the database url with mongodb

MongoDB is allowed by the assignment (it lists MongoDB as an option), so we can switch. It's more than a URL change, though. PostgreSQL used SQLAlchemy, and MongoDB needs a different driver, so three files change. We haven't written any models yet, so nothing is wasted.

Step 2 (redo): MongoDB connection

1. Swap the libraries (venv active, in backend):

powershell
pip uninstall sqlalchemy psycopg2-binary -y
pip install pymongo
pip freeze > requirements.txt

2. Replace your .env. Delete the old DATABASE_URL and TEST_DATABASE_URL lines, or the app will crash with "Extra inputs are not permitted". Use one of these two forms for the URL.

Local MongoDB:

dotenv
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=event_booking
TEST_DATABASE_NAME=event_booking_test

MongoDB Atlas (cloud):

dotenv
MONGODB_URL=mongodb+srv://USERNAME:PASSWORD@cluster0.xxxxx.mongodb.net/
DATABASE_NAME=event_booking
TEST_DATABASE_NAME=event_booking_test

For Atlas, two things often block the connection. In Atlas, open Network Access and allow your IP address. And if the password has special characters like @ # / : %, URL-encode it.

MongoDB creates a database the first time you write to it, so you don't need any CREATE DATABASE command. The test database is just a second name on the same server, which is why this is simpler than PostgreSQL.

Update .env.example with the same lines, using fake values.

3. Replace backend\app\config.py:

python
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings, loaded from environment variables or the .env file."""

    mongodb_url: str
    database_name: str = "event_booking"
    test_database_name: str = "event_booking_test"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()

4. Replace backend\app\database.py:

python
from pymongo import MongoClient
from pymongo.database import Database

from app.config import settings

client = MongoClient(settings.mongodb_url)


def get_db() -> Database:
    """Return the application database. Used as a FastAPI dependency."""
    return client[settings.database_name]

5. Check the connection:

powershell
pytest
python -c "from app.database import client; print(client.admin.command('ping'))"

You should see 1 passed, then {'ok': 1.0}. If the second command waits about 30 seconds and then fails with a timeout, it is almost always the Atlas IP allowlist, or MongoDB isn't running if you use local.

6. Commit and push:

powershell
git add .
git commit -m "chore: switch database from PostgreSQL to MongoDB" -m "Replaced SQLAlchemy and psycopg2 with PyMongo. Settings now read the Mongo URL and separate app and test database names from .env. Used an AI assistant to suggest the configuration layout." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"I use MongoDB because events and bookings map naturally to documents, and it can update seat counts atomically with one operation, which helps stop two people booking the last seat."
"MongoDB has no built-in unique rules unless you ask. For the unique event code rule I'll create a unique index, so the database itself refuses duplicates."
"Tests run against a real MongoDB in a separate database, since the assignment says an in-memory database isn't enough."

Tell me when the ping prints {'ok': 1.0} and say "next". Then we start Step 3 RED: the first failing test for POST /api/auth/register, plus the test fixture that wipes only the test database.

(.venv) PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend>
 pytest
===================== test session starts ======================
platform win32 -- Python 3.13.3, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend   
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.16.0
collected 1 item                                                

tests\test_health.py .                                    [100%]

======================= warnings summary ======================= 
.venv\Lib\site-packages\fastapi\testclient.py:1
  C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend\.venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated; install httpx2 instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
================= 1 passed, 1 warning in 1.67s ================= 
(.venv) PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend>
 python -c "from app.database import client; print(client.admin.command('ping'))"
{'ok': 1.0}
(.venv) PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend>

Connection works: {'ok': 1.0}. If you haven't committed the MongoDB switch yet, do that first:

powershell
git add .
git commit -m "chore: switch database from PostgreSQL to MongoDB" -m "Replaced SQLAlchemy and psycopg2 with PyMongo. Settings now read the Mongo URL and separate app and test database names from .env. Used an AI assistant to suggest the configuration layout." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push
Step 3: RED, register a user

First we need a test helper (a "fixture") so every test starts with an empty test database. Then we write the first failing registration test.

Create backend\tests\conftest.py:

python
import pytest
from fastapi.testclient import TestClient
from pymongo import MongoClient

from app.config import settings
from app.database import get_db
from app.main import app


@pytest.fixture
def db():
    """Give each test a clean, separate test database."""
    # Safety check: never wipe the real application database.
    assert settings.test_database_name != settings.database_name

    mongo_client = MongoClient(settings.mongodb_url)
    mongo_client.drop_database(settings.test_database_name)
    yield mongo_client[settings.test_database_name]
    mongo_client.drop_database(settings.test_database_name)
    mongo_client.close()


@pytest.fixture
def client(db):
    """A test client whose app uses the test database instead of the real one."""
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()

Create backend\tests\test_auth_register.py:

python
def test_register_creates_user_and_returns_201(client):
    payload = {
        "name": "Asha",
        "email": "asha@example.com",
        "password": "Secret123",
    }

    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "asha@example.com"
    assert "id" in body
    assert "password" not in body

Run:

powershell
pytest

You should see 1 failed, 1 passed. The health test passes. The new test fails with assert 404 == 201, because the route /api/auth/register doesn't exist yet. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for user registration" -m "RED: POST /api/auth/register should return 201 with the new user's id and email, and never return the password. Added conftest fixtures that run every test against a clean, separate test database. Used an AI assistant to write the test and fixtures." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The db fixture gives every test an empty test database and deletes it afterwards, so tests never depend on each other. It also asserts that the test database name differs from the real one, so a config mistake can't wipe real data."
"The client fixture uses FastAPI's dependency override to swap the real database for the test database. The application code doesn't change at all for testing. That is Dependency Inversion in practice."
"I check that the password is not in the response from the very first test. Security rules are easier to build in from the start than to add later."

Run pytest and tell me that it shows 1 failed, 1 passed with the 404 message. Then I'll give you Step 3 GREEN, the minimum code to make registration pass.

yes

Step 3: GREEN, make registration pass

Write only enough code to pass the test. We need to install one library to hash passwords, because we never store plain-text passwords:

powershell
pip install bcrypt
pip freeze > requirements.txt

Create backend\app\schemas.py. These describe the data coming in and going out:

python
from pydantic import BaseModel


class UserCreate(BaseModel):
    """Data the client sends to register."""

    name: str
    email: str
    password: str


class UserResponse(BaseModel):
    """Data we send back. It deliberately has no password field."""

    id: str
    name: str
    email: str

Create backend\app\routers\auth.py:

python
import bcrypt
from fastapi import APIRouter, Depends, status
from pymongo.database import Database

from app.database import get_db
from app.schemas import UserCreate, UserResponse

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(user: UserCreate, db: Database = Depends(get_db)):
    """Create a new user account."""
    password_hash = bcrypt.hashpw(user.password.encode(), bcrypt.gensalt()).decode()
    result = db.users.insert_one(
        {"name": user.name, "email": user.email, "password_hash": password_hash}
    )
    return UserResponse(id=str(result.inserted_id), name=user.name, email=user.email)

Update backend\app\main.py to register the new router:

python
from fastapi import FastAPI

from app.routers import auth, health


def create_app() -> FastAPI:
    """Build the FastAPI application and register all routers."""
    application = FastAPI(title="Event Ticket Booking API")
    application.include_router(health.router)
    application.include_router(auth.router)
    return application


app = create_app()

Run:

powershell
pytest

You should see 2 passed.

Commit and push:

powershell
git add .
git commit -m "feat: add user registration endpoint" -m "GREEN: POST /api/auth/register stores the user in MongoDB with a bcrypt password hash and returns 201 with id, name and email only. Used an AI assistant to write the endpoint and schemas." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Green means the smallest code that passes the test. I kept the logic in the route for now and will clean it up in the refactor step."
"I hash the password with bcrypt before saving. Even if the database leaks, attackers don't get real passwords. bcrypt adds a random salt, so two users with the same password get different hashes."
"I use two schemas: one for input and one for output. The response schema has no password field, so a password can't leak by accident."

This code deliberately does not yet handle duplicate emails, bad emails or short passwords. No test demands them yet, and TDD says we add each rule only when a failing test asks for it. We'll do those next.

Run pytest, and when you see 2 passed, say "next". I'll give you the Refactor step, which moves the registration logic out of the route into a service layer.

yes next

Step 3: REFACTOR, move logic out of the route

The test is green, so now we clean up the structure. Right now the route does everything: hashing, saving and building the response. We'll split it into three small pieces, each with one job:

Router: handles HTTP only (request in, response out)
Service: holds the business logic
Security helper: handles password hashing

Create the folder and files:

powershell
mkdir app\services
New-Item app\services\__init__.py -ItemType File

Create backend\app\security.py:

python
import bcrypt


def hash_password(password: str) -> str:
    """Turn a plain password into a salted bcrypt hash that is safe to store."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

Create backend\app\services\user_service.py:

python
from pymongo.database import Database

from app.schemas import UserCreate, UserResponse
from app.security import hash_password


def register_user(db: Database, data: UserCreate) -> UserResponse:
    """Save a new user with a hashed password and return their public details."""
    result = db.users.insert_one(
        {
            "name": data.name,
            "email": data.email,
            "password_hash": hash_password(data.password),
        }
    )
    return UserResponse(id=str(result.inserted_id), name=data.name, email=data.email)

Replace backend\app\routers\auth.py with:

python
from fastapi import APIRouter, Depends, status
from pymongo.database import Database

from app.database import get_db
from app.schemas import UserCreate, UserResponse
from app.services import user_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(user: UserCreate, db: Database = Depends(get_db)):
    """Create a new user account."""
    return user_service.register_user(db, user)

Don't touch the tests. Run:

powershell
pytest

It must still say 2 passed.

Commit and push:

powershell
git add .
git commit -m "refactor: move registration logic into a service layer" -m "REFACTOR: the route now only handles HTTP. Business logic moved to services/user_service.py and password hashing to security.py. Behavior is unchanged and both tests still pass. Used an AI assistant to suggest the layering." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"I follow the Single Responsibility Principle. The route talks HTTP, the service holds business rules, and the security helper does hashing. Each can change without touching the others."
"When I add login, it will reuse security.py, and when I add bookings, they will get their own service. Booking rules like seat limits and cancellation will be easy to unit test without HTTP."
"The tests didn't change during the refactor and still passed. That proves I changed the structure and not the behavior."

You've now finished one full Red-Green-Refactor cycle for registration. Next is the rule we skipped on purpose: duplicate emails must be rejected. That is a Red step with a test that registers the same email twice and expects a clear error.

Say "next" when 2 passed shows.

yes 2 passed shows, then next

If you haven't pushed the refactor commit yet, do that first with the commit command from my last message.

Step 4: RED, reject duplicate emails

Add this test to the end of backend\tests\test_auth_register.py:

python
def test_register_rejects_duplicate_email(client, db):
    payload = {
        "name": "Asha",
        "email": "asha@example.com",
        "password": "Secret123",
    }

    first = client.post("/api/auth/register", json=payload)
    second = client.post("/api/auth/register", json=payload)

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["detail"] == "Email already registered"
    assert db.users.count_documents({"email": "asha@example.com"}) == 1

Run:

powershell
pytest

You should see 1 failed, 2 passed. The new test fails with assert 201 == 409, because right now the app happily creates the same user twice. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for duplicate email registration" -m "RED: registering the same email twice should return 409 with the message 'Email already registered' and keep only one user in the database. It fails because duplicates are currently accepted. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"This test checks three things: the status code (409 Conflict is the standard code for 'this already exists'), a clear error message, and that the database really has only one user. Checking the database matters because a response alone can hide a bug."
"I wrote this rule as its own failing test instead of adding it earlier. TDD means each rule is driven by a test, so I know every line of code exists for a reason."
"The assignment asks for clear errors on rule violations, so I assert the exact message, not just the status code."

Run pytest and tell me it shows 1 failed, 2 passed with 201 == 409. Then I'll give you Step 4 GREEN. It will also add a unique index in MongoDB, so even two requests arriving at the same moment can't create duplicates.

yes 1 failed ,2 passed with 201==409 then next Green

Step 4: GREEN, reject duplicate emails

One change from what I said last time. I promised a unique index in this step. It needs its own test and some startup wiring, so it gets its own Red-Green cycle a bit later. For now we write the simplest code that passes the test.

Create backend\app\errors.py:

python
class EmailAlreadyRegisteredError(Exception):
    """Raised when someone registers with an email that already has an account."""

Update backend\app\services\user_service.py:

python
from pymongo.database import Database

from app.errors import EmailAlreadyRegisteredError
from app.schemas import UserCreate, UserResponse
from app.security import hash_password


def register_user(db: Database, data: UserCreate) -> UserResponse:
    """Save a new user with a hashed password and return their public details."""
    if db.users.find_one({"email": data.email}):
        raise EmailAlreadyRegisteredError()

    result = db.users.insert_one(
        {
            "name": data.name,
            "email": data.email,
            "password_hash": hash_password(data.password),
        }
    )
    return UserResponse(id=str(result.inserted_id), name=data.name, email=data.email)

Update backend\app\routers\auth.py:

python
from fastapi import APIRouter, Depends, HTTPException, status
from pymongo.database import Database

from app.database import get_db
from app.errors import EmailAlreadyRegisteredError
from app.schemas import UserCreate, UserResponse
from app.services import user_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(user: UserCreate, db: Database = Depends(get_db)):
    """Create a new user account."""
    try:
        return user_service.register_user(db, user)
    except EmailAlreadyRegisteredError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

Run:

powershell
pytest

You should see 3 passed.

Commit and push:

powershell
git add .
git commit -m "feat: reject registration with an already used email" -m "GREEN: the service checks for an existing user with the same email and raises EmailAlreadyRegisteredError. The route turns it into a 409 response with a clear message. Used an AI assistant to write the check and error handling." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The service decides the business rule and raises a plain Python error. It knows nothing about HTTP. The route translates that error into a 409 response. That keeps business logic reusable and easy to test."
"I know this check has a weakness: two requests arriving at the exact same moment could both pass the check. The proper fix is a unique index in the database, and I'm adding it in its own test-driven step."
"I only wrote what the test needed. I didn't add email format or password length checks yet, because no test asks for them."

Run pytest and when you see 3 passed, say "next". I'll give you the Refactor step, where we move the error-to-response translation out of the route, so every future route can reuse it.

next

Step 4: REFACTOR, one place for error handling

The tests are green, so now we clean up. Right now the route has its own try/except that turns the error into a 409. Every future rule (duplicate event code, invalid ticket count, sold out) would need the same code copied into its route. We'll move this into one central error handler.

Replace backend\app\errors.py:

python
class DomainError(Exception):
    """Base class for every business-rule violation in the app."""

    message = "Something went wrong"


class EmailAlreadyRegisteredError(DomainError):
    """Raised when someone registers with an email that already has an account."""

    message = "Email already registered"

Create backend\app\error_handlers.py:

python
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.errors import DomainError, EmailAlreadyRegisteredError

# Which HTTP status each business error should produce.
STATUS_BY_ERROR: dict[type[DomainError], int] = {
    EmailAlreadyRegisteredError: status.HTTP_409_CONFLICT,
}


def register_error_handlers(application: FastAPI) -> None:
    """Turn business errors raised anywhere in the app into clean JSON responses."""

    @application.exception_handler(DomainError)
    async def handle_domain_error(request: Request, error: DomainError):
        code = STATUS_BY_ERROR.get(type(error), status.HTTP_400_BAD_REQUEST)
        return JSONResponse(status_code=code, content={"detail": error.message})

Replace backend\app\routers\auth.py. The route is simple again:

python
from fastapi import APIRouter, Depends, status
from pymongo.database import Database

from app.database import get_db
from app.schemas import UserCreate, UserResponse
from app.services import user_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(user: UserCreate, db: Database = Depends(get_db)):
    """Create a new user account."""
    return user_service.register_user(db, user)

Replace backend\app\main.py:

python
from fastapi import FastAPI

from app.error_handlers import register_error_handlers
from app.routers import auth, health


def create_app() -> FastAPI:
    """Build the FastAPI application and register all routers."""
    application = FastAPI(title="Event Ticket Booking API")
    register_error_handlers(application)
    application.include_router(health.router)
    application.include_router(auth.router)
    return application


app = create_app()

Don't touch the tests. Run:

powershell
pytest

It must still say 3 passed.

Commit and push:

powershell
git add .
git commit -m "refactor: centralize business error handling" -m "REFACTOR: added a DomainError base class and one exception handler that maps business errors to HTTP responses. The auth route no longer needs its own try/except. Behavior is unchanged and all tests still pass. Used an AI assistant to suggest the error handler design." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Services raise business errors like EmailAlreadyRegisteredError. They know nothing about HTTP. One handler in one file decides the status code, so the rules about errors live in a single place."
"For the next rules I only need to add a new error class and one line in STATUS_BY_ERROR. I don't touch the routes. This is the Open/Closed Principle: open for extension, closed for modification."
"The response format stays the same ({"detail": ...}), so the frontend can show every error message the same way."

Registration now has a working happy path and a duplicate check. Next is the weakness I mentioned: two requests at the same moment could both pass the "email exists" check. The next cycle is a Red test for a MongoDB unique index, so the database itself enforces the rule.

Say "next" when 3 passed shows.

next

Step 5: RED, the database must refuse duplicate emails

The service check can be beaten by two requests arriving at the same moment. We want MongoDB itself to refuse a second user with the same email. So the test talks to the database directly and skips the API.

Create backend\tests\test_database_indexes.py:

python
import pytest
from pymongo.errors import DuplicateKeyError

from app.database import ensure_indexes


def test_database_rejects_two_users_with_the_same_email(db):
    ensure_indexes(db)

    db.users.insert_one({"email": "asha@example.com"})

    with pytest.raises(DuplicateKeyError):
        db.users.insert_one({"email": "asha@example.com"})

Run:

powershell
pytest

This time pytest does not show 1 failed. You will see something like:

ImportError: cannot import name 'ensure_indexes' from 'app.database'
Interrupted: 1 error during collection

That is the correct red, the same kind we had in Step 1. The function we want to test doesn't exist yet. Pytest stops the whole run when a test file can't even be imported, so your other tests don't run this time.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for unique email index" -m "RED: the database itself should refuse two users with the same email, even if two requests arrive at the same moment. It fails because ensure_indexes does not exist yet. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"My service already checks for an existing email, but a check followed by an insert is two steps. If two requests run at the same time, both can pass the check before either saves. This is called a race condition."
"The only real fix is to let the database enforce the rule with a unique index. The database handles one write at a time on a unique key, so it can't be tricked."
"This test bypasses the API on purpose. It tests the database rule alone, so if it ever fails I know the index is the problem and not the route."
"The same idea will protect the unique event code rule later."

Run pytest, confirm you see the ImportError ... ensure_indexes message, and say "next". I'll give you Step 5 GREEN: the ensure_indexes function, plus running it when the app starts. Then the route can also turn a duplicate-key error into the same clean 409 message.

next

Step 5: GREEN, add the unique index

Write only the function the test needs. Replace backend\app\database.py:

python
from pymongo import ASCENDING, MongoClient
from pymongo.database import Database

from app.config import settings

client = MongoClient(settings.mongodb_url)


def get_db() -> Database:
    """Return the application database. Used as a FastAPI dependency."""
    return client[settings.database_name]


def ensure_indexes(db: Database) -> None:
    """Create the rules the database must enforce itself. Safe to run many times."""
    db.users.create_index([("email", ASCENDING)], unique=True)

Run:

powershell
pytest

You should see 4 passed.

Commit and push:

powershell
git add .
git commit -m "feat: add unique index on user email" -m "GREEN: ensure_indexes creates a unique index on users.email so MongoDB itself refuses duplicate emails. Used an AI assistant to write the function." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"An index is like the index of a book. A unique index also adds a rule: two documents can't have the same value in that field. MongoDB checks this itself, so no race condition can get past it."
"create_index is idempotent. If the index already exists, running it again does nothing, so it's safe to run every time the app starts."
"The function is still not called anywhere in the real app. That is deliberate. The test only asked for the function, so the wiring comes in the refactor step."

Run pytest, and when you see 4 passed, say "next". In the Refactor step we make the app call ensure_indexes on startup, so your real database gets the index and not just the test. After that, the cycle for the race condition itself will follow: a Red test that turns MongoDB's DuplicateKeyError into the same clean 409 message.

next

Step 5: REFACTOR, create the index when the app starts

The test passes, but your real database doesn't have the index yet, because ensure_indexes is never called by the app. We'll call it on startup using FastAPI's lifespan hook, which runs code once when the server starts.

Strictly this is wiring and not a pure refactor, because the app now does something new at startup. No test covers it, since the test client doesn't run startup code. So we verify it by hand below.

Replace backend\app\main.py:

python
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import ensure_indexes, get_db
from app.error_handlers import register_error_handlers
from app.routers import auth, health


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Run setup once when the server starts."""
    ensure_indexes(get_db())
    yield


def create_app() -> FastAPI:
    """Build the FastAPI application and register all routers."""
    application = FastAPI(title="Event Ticket Booking API", lifespan=lifespan)
    register_error_handlers(application)
    application.include_router(health.router)
    application.include_router(auth.router)
    return application


app = create_app()

Run the tests:

powershell
pytest

You should still see 4 passed.

Verify by hand. Start the server:

powershell
uvicorn app.main:app --reload

Wait until it says Application startup complete, then stop it with Ctrl+C. Now check that the index exists in your real database:

powershell
python -c "from app.database import get_db; print(get_db().users.index_information())"

The output should include 'email_1' with 'unique': True.

Commit and push:

powershell
git add .
git commit -m "chore: create database indexes on app startup" -m "Wired ensure_indexes into the FastAPI lifespan so the unique email index exists in the real database. Verified manually by starting the server and listing the indexes. Used an AI assistant to suggest the lifespan setup." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"lifespan is FastAPI's way to run code at startup and shutdown. I use it to make sure the database rules exist before the first request arrives."
"Because create_index is safe to run many times, restarting the server never causes a problem."
"I was honest in the commit message that I checked this by hand. The test client doesn't run startup code, and tests use their own database, so I kept production startup out of the tests."

Say "next" when you've done the check. The next cycle is the race-condition case itself. The Red test will make the real route handle MongoDB's DuplicateKeyError, so if two requests slip past the email check, the second one still gets the clean 409 Email already registered message and not a 500 error.

next

Step 6: RED, a duplicate that slips past the check

Now we test the race condition from the last few steps. In real life it is hard to make two requests collide on purpose, so the test simulates it. First it puts a user straight into the database. Then it makes the service's "does this email exist?" check wrongly find nothing, which is exactly what happens when two requests overlap. The database index is the only thing left to stop the duplicate.

Add this to the end of backend\tests\test_auth_register.py, and add the four imports at the top of the file:

python
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.database import ensure_indexes
from app.main import app
python
def test_register_returns_409_when_duplicate_slips_past_the_email_check(client, db):
    ensure_indexes(db)
    db.users.insert_one(
        {"name": "Asha", "email": "asha@example.com", "password_hash": "x"}
    )
    payload = {
        "name": "Asha",
        "email": "asha@example.com",
        "password": "Secret123",
    }
    # Return real HTTP responses instead of raising crashes inside the test.
    lenient_client = TestClient(app, raise_server_exceptions=False)

    # Simulate the race: the "does this email exist?" check finds nothing.
    with patch("pymongo.collection.Collection.find_one", return_value=None):
        response = lenient_client.post("/api/auth/register", json=payload)

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"
    assert db.users.count_documents({"email": "asha@example.com"}) == 1

The client fixture is in the parameter list only because it switches the app to the test database. The test then uses its own lenient_client for the request.

Run:

powershell
pytest

You should see 1 failed, 4 passed. The new test fails with assert 500 == 409. The database index correctly blocks the duplicate, but the app doesn't know how to handle MongoDB's DuplicateKeyError, so the user gets a generic 500 server error. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for duplicate email race condition" -m "RED: if two requests pass the email check at the same moment, the unique index blocks the second insert, and the API should still answer 409 Email already registered. It fails with a 500 because DuplicateKeyError is not handled. The race is simulated by making the existence check return nothing. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Race conditions are hard to reproduce, so I simulate the exact moment it goes wrong: the check says 'no such user' while the user already exists. Then I test that the second layer of defense, the unique index, gives the user a proper error."
"The test shows that the user would currently get a 500 error. A 500 means 'our bug', but this case is the user's mistake, so it should be a 409."
"I used raise_server_exceptions=False so the test sees what a real client would see, an HTTP response, and not a Python crash."
"Mocking is only used to create the situation. The index and the database are real, so the test still proves the database enforces the rule."

Run pytest, confirm 1 failed, 4 passed with 500 == 409, and say "next" for Step 6 GREEN.

next

Wiring duplicate-email errors into the user service.
Step 6: GREEN, handle the duplicate-key error

The smallest fix is in the service. When MongoDB refuses the insert because of the unique index, we raise the same business error as before. The central handler from Step 4 then turns it into a 409, so the route and the handler don't change.

Replace backend\app\services\user_service.py:

python
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.errors import EmailAlreadyRegisteredError
from app.schemas import UserCreate, UserResponse
from app.security import hash_password


def register_user(db: Database, data: UserCreate) -> UserResponse:
    """Save a new user with a hashed password and return their public details."""
    if db.users.find_one({"email": data.email}):
        raise EmailAlreadyRegisteredError()

    try:
        result = db.users.insert_one(
            {
                "name": data.name,
                "email": data.email,
                "password_hash": hash_password(data.password),
            }
        )
    except DuplicateKeyError:
        # Another request saved the same email between our check and our insert.
        raise EmailAlreadyRegisteredError()

    return UserResponse(id=str(result.inserted_id), name=data.name, email=data.email)

Run:

powershell
pytest

You should see 5 passed.

Commit and push:

powershell
git add .
git commit -m "fix: return 409 when the database rejects a duplicate email" -m "GREEN: the service catches DuplicateKeyError from the unique index and raises EmailAlreadyRegisteredError, so a race between two requests gives the same clean 409 response instead of a 500. Used an AI assistant to write the error handling." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"I now have two layers of defense. The first is a quick check that gives a friendly answer in nearly every case. The second is the unique index, which is the final guard, and the service converts its error into the same message."
"I reused EmailAlreadyRegisteredError, so the central handler produced the 409 without any new code. This is why I built the handler in Step 4."
"The user never sees a 500 for something that was their mistake, and the API response is identical in both cases."

Run pytest, and when you see 5 passed, say "next". The Refactor step is small this time. The service has two spots that raise the same error, and the test file has the same payload repeated three times, so we'll tidy both. After that, registration is done except for input validation (bad emails, short passwords), which gets its own Red-Green cycle before we move on to login.

next

Step 6: REFACTOR, remove repetition

Two small cleanups. Behavior stays the same, and pytest must still show 5 passed afterwards.

1. The service. The duplicate-key handling is mixed into the main function. We split it into two small helper functions, so the main function reads like a short story.

Replace backend\app\services\user_service.py:

python
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.errors import EmailAlreadyRegisteredError
from app.schemas import UserCreate, UserResponse
from app.security import hash_password


def register_user(db: Database, data: UserCreate) -> UserResponse:
    """Create a new user account and return their public details."""
    if _email_exists(db, data.email):
        raise EmailAlreadyRegisteredError()

    user_id = _insert_user(db, data)
    return UserResponse(id=user_id, name=data.name, email=data.email)


def _email_exists(db: Database, email: str) -> bool:
    """Quick friendly check. The unique index is the final guard."""
    return db.users.find_one({"email": email}) is not None


def _insert_user(db: Database, data: UserCreate) -> str:
    """Save the user with a hashed password and return the new id."""
    try:
        result = db.users.insert_one(
            {
                "name": data.name,
                "email": data.email,
                "password_hash": hash_password(data.password),
            }
        )
    except DuplicateKeyError as error:
        # Another request saved the same email after our quick check.
        raise EmailAlreadyRegisteredError() from error
    return str(result.inserted_id)

2. The tests. The same request body is written out three times. We move it into one fixture. The tests check exactly the same things as before.

Replace backend\tests\test_auth_register.py:

python
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.database import ensure_indexes
from app.main import app


@pytest.fixture
def payload():
    """A valid registration request body, reused by the tests below."""
    return {"name": "Asha", "email": "asha@example.com", "password": "Secret123"}


def test_register_creates_user_and_returns_201(client, payload):
    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == payload["email"]
    assert "id" in body
    assert "password" not in body


def test_register_rejects_duplicate_email(client, db, payload):
    first = client.post("/api/auth/register", json=payload)
    second = client.post("/api/auth/register", json=payload)

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["detail"] == "Email already registered"
    assert db.users.count_documents({"email": payload["email"]}) == 1


def test_register_returns_409_when_duplicate_slips_past_the_email_check(
    client, db, payload
):
    # `client` is needed so the app uses the test database.
    ensure_indexes(db)
    db.users.insert_one(
        {"name": "Asha", "email": payload["email"], "password_hash": "x"}
    )
    # Return real HTTP responses instead of raising crashes inside the test.
    lenient_client = TestClient(app, raise_server_exceptions=False)

    # Simulate the race: the "does this email exist?" check finds nothing.
    with patch("pymongo.collection.Collection.find_one", return_value=None):
        response = lenient_client.post("/api/auth/register", json=payload)

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"
    assert db.users.count_documents({"email": payload["email"]}) == 1

Run:

powershell
pytest

You must see 5 passed.

Commit and push:

powershell
git add .
git commit -m "refactor: split registration service and share test payload" -m "REFACTOR: moved the email check and the insert into small helper functions, and replaced the request body repeated in three tests with one fixture. Behavior is unchanged and all tests still pass. Used an AI assistant to suggest the helpers." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"register_user now reads as three lines: check, save, return. Each helper does one thing, and the comments say why there are two layers of protection."
"raise ... from error keeps the original MongoDB error attached, so if I debug later I can still see what really happened."
"Refactoring tests is fine when they still check the same things. I removed copy-paste so that if the registration body changes, I fix one place and not three."

Say "next" when you see 5 passed. The next cycle is input validation. The first Red test will be that a registration with a badly formed email, like not-an-email, is rejected with a 422 error.

next

Step 7: RED, reject a badly formed email

Right now email is a plain str, so the API accepts not-an-email and saves a user with it. We write the test first.

Add this test to the end of backend\tests\test_auth_register.py:

python
def test_register_rejects_invalid_email(client, db, payload):
    payload["email"] = "not-an-email"

    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 422
    assert db.users.count_documents({}) == 0

The payload fixture gives each test its own fresh copy, so changing the email here doesn't affect the other tests.

Run:

powershell
pytest

You should see 1 failed, 5 passed. The new test fails with assert 201 == 422, because the API currently creates a user with that bad email. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for invalid email on registration" -m "RED: registering with an email like not-an-email should return 422 and save nothing. It fails because the email field is currently accepted as any text. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"422 Unprocessable Entity is what FastAPI returns when the request data is the wrong shape. The request was understood, but its content is invalid."
"The test also checks that the database stayed empty. A rejected request must not leave anything behind."
"I'm testing one validation rule per test. When a test fails, its name tells me exactly which rule broke."

Run pytest, confirm 1 failed, 5 passed with 201 == 422, and say "next". For Step 7 GREEN we install one small library and change one line in the schema.

next

Step 7: GREEN, validate the email

Pydantic (the library FastAPI uses to check incoming data) already knows how to validate emails. It needs one extra package.

powershell
pip install email-validator
pip freeze > requirements.txt

Replace backend\app\schemas.py:

python
from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    """Data the client sends to register."""

    name: str
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Data we send back. It deliberately has no password field."""

    id: str
    name: str
    email: str

The only change is email: str becoming email: EmailStr in UserCreate, plus the import. We leave UserResponse alone, since it only sends back emails that are already valid.

Run:

powershell
pytest

You should see 6 passed.

Commit and push:

powershell
git add .
git commit -m "feat: validate email format on registration" -m "GREEN: the email field in UserCreate now uses Pydantic's EmailStr, so malformed emails get a 422 response and nothing is saved. Added the email-validator dependency. Used an AI assistant to suggest the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"I didn't write my own email regex. Email rules are complicated, and a tested library does it better than my own pattern. The test proves it's wired in."
"FastAPI checks the request body against the schema before my route code runs. A bad email never reaches the service or the database."
"It was a one-line change because validation lives in the schema. The route and the service stayed untouched."

Run pytest, and when you see 6 passed, say "next". The Refactor step is small here, so we'll look at whether anything needs cleaning. If not, that is a valid outcome, and I'll explain why. After that comes the next validation rule: a minimum password length.

next

Step 7: REFACTOR, nothing to change

I checked the code from this cycle, and it doesn't need cleaning:

The only production change was one line in schemas.py (str became EmailStr). It is already short and clear.
The route and the service didn't change, and they are still small.
The new test is short, has one clear reason to fail, and reuses the payload fixture.

So there is no refactor commit this time. Skip the commit and push, because your Green commit is already pushed.

Run pytest once to be sure the working tree is clean and green:

powershell
pytest
git status

You should see 6 passed and nothing to commit, working tree clean.

How to explain it in the interview:

"Red-Green-Refactor doesn't mean I must change code in every refactor step. The refactor step is where I look for duplication or unclear code. When there is none, I leave it alone."
"Making changes just to have a refactor commit would add noise to the history and risk new bugs. A clean history with only meaningful commits is easier to review."
"In earlier cycles the refactor step did matter: the router split, the service layer and the central error handler. I do it when the code asks for it."
What's next

The next rule is password strength. The Red test will register with a too-short password (for example abc) and expect a 422 error with nothing saved. I'll use a minimum of 8 characters, which is a common standard. Tell me if you want a different number.

Say "next" when you're ready.

next

Writing a test for password length validation.
Step 8: RED, reject a short password

Right now password is a plain str, so the API accepts a password like abc. We'll use a minimum of 8 characters. Write the test first.

Add this test to the end of backend\tests\test_auth_register.py:

python
def test_register_rejects_short_password(client, db, payload):
    payload["password"] = "abc"

    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 422
    assert db.users.count_documents({}) == 0

Run:

powershell
pytest

You should see 1 failed, 6 passed. The new test fails with assert 201 == 422, because the API currently creates a user with the password abc. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for too short password on registration" -m "RED: registering with a password shorter than 8 characters should return 422 and save nothing. It fails because any password is currently accepted. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"This test has the same shape as the invalid email test: bad input, then a 422, then nothing saved. Keeping tests in a consistent shape makes them easy to read."
"I tested one clearly bad value, abc. The boundary (exactly 7 versus 8 characters) is a good extra test, and I can add it as a cheap one after the rule works."
"I chose 8 characters as the minimum because it is a common baseline. The rule lives in one place, so it is easy to change later."

Run pytest, confirm 1 failed, 6 passed with 201 == 422, and say "next" for Step 8 GREEN. It is a one-line change in the schema again.

next

Step 8: GREEN, enforce the minimum length

Pydantic has a built-in way to set a minimum length. Replace backend\app\schemas.py:

python
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    """Data the client sends to register."""

    name: str
    email: EmailStr
    password: str = Field(min_length=8)


class UserResponse(BaseModel):
    """Data we send back. It deliberately has no password field."""

    id: str
    name: str
    email: str

The changes are the Field import and password: str = Field(min_length=8).

Run:

powershell
pytest

You should see 7 passed.

Commit and push:

powershell
git add .
git commit -m "feat: require a minimum password length on registration" -m "GREEN: the password field in UserCreate now has min_length=8, so short passwords get a 422 response and nothing is saved. Used an AI assistant to suggest the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Like the email rule, this lives in the schema, so FastAPI rejects short passwords before my route or service runs."
"The 8 is written in one place. If the security policy changes, I edit one number and the tests tell me if anything breaks."
"I only enforce length. Rules like 'must contain a symbol' can annoy users without making passwords much stronger, so I left them out on purpose."

Run pytest, and when you see 7 passed, say "next". The Refactor step is worth a quick look this time, because the same payload checks keep appearing in the tests. If nothing needs changing, I'll tell you honestly, as I did last time. After that registration is finished, and we start login.

next

Step 8: REFACTOR, merge the two validation tests

I looked at the tests. The invalid email test and the short password test have exactly the same shape: change one field to a bad value, expect 422, expect nothing saved. We can merge them into one parametrized test. Pytest runs it once per case, so you still get two separate results. The production code needs no change.

Replace backend\tests\test_auth_register.py:

python
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.database import ensure_indexes
from app.main import app


@pytest.fixture
def payload():
    """A valid registration request body, reused by the tests below."""
    return {"name": "Asha", "email": "asha@example.com", "password": "Secret123"}


def test_register_creates_user_and_returns_201(client, payload):
    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == payload["email"]
    assert "id" in body
    assert "password" not in body


def test_register_rejects_duplicate_email(client, db, payload):
    first = client.post("/api/auth/register", json=payload)
    second = client.post("/api/auth/register", json=payload)

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["detail"] == "Email already registered"
    assert db.users.count_documents({"email": payload["email"]}) == 1


def test_register_returns_409_when_duplicate_slips_past_the_email_check(
    client, db, payload
):
    # `client` is needed so the app uses the test database.
    ensure_indexes(db)
    db.users.insert_one(
        {"name": "Asha", "email": payload["email"], "password_hash": "x"}
    )
    # Return real HTTP responses instead of raising crashes inside the test.
    lenient_client = TestClient(app, raise_server_exceptions=False)

    # Simulate the race: the "does this email exist?" check finds nothing.
    with patch("pymongo.collection.Collection.find_one", return_value=None):
        response = lenient_client.post("/api/auth/register", json=payload)

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"
    assert db.users.count_documents({"email": payload["email"]}) == 1


@pytest.mark.parametrize(
    "field, bad_value",
    [
        ("email", "not-an-email"),
        ("password", "abc"),
    ],
)
def test_register_rejects_invalid_input(client, db, payload, field, bad_value):
    payload[field] = bad_value

    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 422
    assert db.users.count_documents({}) == 0

Run:

powershell
pytest

You must still see 7 passed. The count is the same because the one parametrized test counts as two.

Commit and push:

powershell
git add .
git commit -m "refactor: merge registration validation tests into one parametrized test" -m "REFACTOR: the invalid email and short password tests had the same structure, so they now share one parametrized test. Same cases, same assertions, no production code changed. Used an AI assistant to suggest the parametrization." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"When two tests differ only in their input, I use pytest.mark.parametrize. Each case still runs and fails on its own, so the failure message tells me which input broke."
"Adding a new validation rule later, like a name that can't be empty, is now one extra line in the list and not a whole new test."
"I changed only tests in this refactor, and the number of passing tests stayed at 7. That shows I kept the same coverage."

Registration is now finished: it creates users, hashes passwords, rejects duplicates at two layers, and validates email and password.

What's next

Login: POST /api/auth/login. The first Red test will register a user, log in with the right email and password, and expect 200 with an access token (JWT) in the response.

Say "next" when you're ready.

next

Step 9: RED, log in with the right credentials

Login has three parts: find the user, check the password, and return a token. We start with the happy path. The test registers a user through the real API, logs in with the same credentials, and expects a 200 with a JWT access token.

Create backend\tests\test_auth_login.py:

python
import pytest


@pytest.fixture
def credentials():
    """Email and password of a user that registers in the tests below."""
    return {"email": "asha@example.com", "password": "Secret123"}


@pytest.fixture
def registered_user(client, credentials):
    """Create a user through the real API so login has someone to find."""
    response = client.post(
        "/api/auth/register", json={"name": "Asha", **credentials}
    )
    assert response.status_code == 201


def test_login_returns_access_token(client, registered_user, credentials):
    response = client.post("/api/auth/login", json=credentials)

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]

Run:

powershell
pytest

You should see 1 failed, 7 passed. The new test fails with assert 404 == 200, because /api/auth/login doesn't exist yet. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for user login" -m "RED: logging in with a registered email and the right password should return 200 with a bearer access token. It fails because the login route does not exist yet. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The registered_user fixture creates the user through the real register endpoint, not by inserting into the database. So the login test also proves that registration and login work together, for example that the password hash that was saved can be checked."
"A JWT (JSON Web Token) is a signed string the server hands out after a successful login. The client sends it back with later requests, and the server can trust it without looking up a session. bearer is the standard word for this kind of token."
"I assert that the token exists but not what it contains. The details of the token will get their own tests when I protect endpoints."
"I started with the happy path only. Wrong password and unknown email are separate rules, so each will get its own failing test."

Run pytest, confirm 1 failed, 7 passed with 404 == 200, and say "next". Step 9 GREEN needs one more library (PyJWT) and a secret key in your .env, so I'll walk you through that carefully.

next

Step 9: GREEN, return a token on login

Before the code, a note on what this step does not do. We write only what the test demands. The test only logs in with correct credentials, so this version finds the user and returns a token, but it does not check the password yet. That is on purpose. The next Red test, "wrong password is rejected", will force us to add the check. This is a normal TDD move: a test can only drive code it asks for. It is an in-between state, so don't deploy it.

1. Install the JWT library:

powershell
pip install pyjwt
pip freeze > requirements.txt

2. Create a secret key. The server uses it to sign tokens. Generate one:

powershell
python -c "import secrets; print(secrets.token_hex(32))"

Add this line to your backend\.env with the generated value. Do this before running pytest, or every test will crash with "Field required":

dotenv
JWT_SECRET_KEY=paste-the-generated-value-here

Add the same line to .env.example, but with a fake value like JWT_SECRET_KEY=change-me. Never commit the real secret. Anyone who knows it can forge tokens.

3. Replace backend\app\config.py:

python
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings, loaded from environment variables or the .env file."""

    mongodb_url: str
    database_name: str = "event_booking"
    test_database_name: str = "event_booking_test"

    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()

4. Replace backend\app\security.py:

python
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.config import settings


def hash_password(password: str) -> str:
    """Turn a plain password into a salted bcrypt hash that is safe to store."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def create_access_token(user_id: str) -> str:
    """Create a signed JWT that identifies the user and expires after a while."""
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )
    claims = {"sub": user_id, "exp": expires_at}
    return jwt.encode(claims, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)

5. Replace backend\app\schemas.py:

python
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    """Data the client sends to register."""

    name: str
    email: EmailStr
    password: str = Field(min_length=8)


class UserResponse(BaseModel):
    """Data we send back. It deliberately has no password field."""

    id: str
    name: str
    email: str


class LoginRequest(BaseModel):
    """Data the client sends to log in."""

    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """The access token we hand back after a successful login."""

    access_token: str
    token_type: str = "bearer"

6. Add login to backend\app\services\user_service.py. Update the imports at the top, then add the function at the end of the file:

python
from app.schemas import LoginRequest, TokenResponse, UserCreate, UserResponse
from app.security import create_access_token, hash_password
python
def login_user(db: Database, data: LoginRequest) -> TokenResponse:
    """Log a user in and return an access token."""
    user = db.users.find_one({"email": data.email})
    return TokenResponse(access_token=create_access_token(str(user["_id"])))

7. Replace backend\app\routers\auth.py:

python
from fastapi import APIRouter, Depends, status
from pymongo.database import Database

from app.database import get_db
from app.schemas import LoginRequest, TokenResponse, UserCreate, UserResponse
from app.services import user_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(user: UserCreate, db: Database = Depends(get_db)):
    """Create a new user account."""
    return user_service.register_user(db, user)


@router.post("/login", response_model=TokenResponse)
def login(credentials: LoginRequest, db: Database = Depends(get_db)):
    """Log in with email and password and receive an access token."""
    return user_service.login_user(db, credentials)

Run:

powershell
pytest

You should see 8 passed.

Commit and push. Check first that git status does not list .env, since it is git-ignored and must not appear.

powershell
git add .
git commit -m "feat: add login endpoint that returns a JWT" -m "GREEN: POST /api/auth/login finds the user by email and returns a signed bearer token. The password check is intentionally not there yet, because the next failing test will drive it. Added PyJWT and the JWT settings. Used an AI assistant to write the token helper and the endpoint." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"A JWT has three parts: a header, a payload with claims like sub (who the user is) and exp (when it stops working), and a signature made with my secret key. The server can check the signature without looking anything up in the database."
"The token carries only the user id and an expiry, never the password or other private data, because anyone holding the token can read the payload."
"The secret key lives in .env and is never committed. In .env.example I only show a placeholder."
"My first Green is deliberately incomplete. I wrote only what the test needed, and the next failing test, wrong password, will force the real check. That is how TDD builds behavior one proven step at a time."

Run pytest, and when you see 8 passed, say "next". The Refactor step will be short, and then we write the Red test that proves a wrong password must be rejected with a 401.

next

Step 9: REFACTOR, nothing needed

I checked the code from this cycle and found nothing worth changing yet:

security.py holds password hashing and token creation. Both are about security and each function is short and clear.
login_user is two lines, and the route is thin.
Splitting files now would be speculation. If the token code grows (decoding, expiry checks), that is the moment to split, and a test will already protect the move.

So there is no refactor commit this time. Your Green commit stands as it is.

Step 10: RED, wrong password must be rejected

Our login currently lets anyone in who knows an email, because the password is never checked. The test will force us to fix that.

Add this test to the end of backend\tests\test_auth_login.py:

python
def test_login_rejects_wrong_password(client, registered_user, credentials):
    response = client.post(
        "/api/auth/login", json={**credentials, "password": "WrongPass999"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"
    assert "access_token" not in response.json()

Run:

powershell
pytest

You should see 1 failed, 8 passed. The new test fails with assert 200 == 401, because the API currently hands a token to someone with the wrong password. That is the correct red, and it shows the security hole is real.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for login with a wrong password" -m "RED: logging in with the wrong password should return 401 with the message 'Invalid email or password' and no token. It fails because the password is not checked yet, so any password is accepted. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"My earlier Green was deliberately incomplete. This test is the one that closes the gap, and it fails with a real security hole, which shows why the test was needed."
"401 Unauthorized means 'we don't know who you are'. The message says 'Invalid email or password' and does not say which one was wrong. If it said 'wrong password', an attacker could use the API to find out which emails have accounts."
"The test also checks that no token is in the response, so a failed login can't leak one."

Run pytest, confirm 1 failed, 8 passed with 200 == 401, and say "next". Step 10 GREEN adds a password check using bcrypt and a new business error. After that, an unknown email gets its own Red test, since right now it would crash with a 500.

next

Step 10: GREEN, check the password

We add three small pieces: a function that checks a password against its hash, a new business error, and the 401 mapping. Per the plan, we write only what this test needs. A login with an unknown email will still crash, and that gets its own Red test next.

1. Replace backend\app\security.py:

python
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.config import settings


def hash_password(password: str) -> str:
    """Turn a plain password into a salted bcrypt hash that is safe to store."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    """Check a plain password against a stored bcrypt hash."""
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def create_access_token(user_id: str) -> str:
    """Create a signed JWT that identifies the user and expires after a while."""
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )
    claims = {"sub": user_id, "exp": expires_at}
    return jwt.encode(claims, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)

2. Replace backend\app\errors.py:

python
class DomainError(Exception):
    """Base class for every business-rule violation in the app."""

    message = "Something went wrong"


class EmailAlreadyRegisteredError(DomainError):
    """Raised when someone registers with an email that already has an account."""

    message = "Email already registered"


class InvalidCredentialsError(DomainError):
    """Raised when the email or password given at login is wrong."""

    message = "Invalid email or password"

3. Replace backend\app\error_handlers.py:

python
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.errors import (
    DomainError,
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
)

# Which HTTP status each business error should produce.
STATUS_BY_ERROR: dict[type[DomainError], int] = {
    EmailAlreadyRegisteredError: status.HTTP_409_CONFLICT,
    InvalidCredentialsError: status.HTTP_401_UNAUTHORIZED,
}


def register_error_handlers(application: FastAPI) -> None:
    """Turn business errors raised anywhere in the app into clean JSON responses."""

    @application.exception_handler(DomainError)
    async def handle_domain_error(request: Request, error: DomainError):
        code = STATUS_BY_ERROR.get(type(error), status.HTTP_400_BAD_REQUEST)
        return JSONResponse(status_code=code, content={"detail": error.message})

4. Replace backend\app\services\user_service.py:

python
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.errors import EmailAlreadyRegisteredError, InvalidCredentialsError
from app.schemas import LoginRequest, TokenResponse, UserCreate, UserResponse
from app.security import create_access_token, hash_password, verify_password


def register_user(db: Database, data: UserCreate) -> UserResponse:
    """Create a new user account and return their public details."""
    if _email_exists(db, data.email):
        raise EmailAlreadyRegisteredError()

    user_id = _insert_user(db, data)
    return UserResponse(id=user_id, name=data.name, email=data.email)


def login_user(db: Database, data: LoginRequest) -> TokenResponse:
    """Log a user in and return an access token."""
    user = db.users.find_one({"email": data.email})
    if not verify_password(data.password, user["password_hash"]):
        raise InvalidCredentialsError()
    return TokenResponse(access_token=create_access_token(str(user["_id"])))


def _email_exists(db: Database, email: str) -> bool:
    """Quick friendly check. The unique index is the final guard."""
    return db.users.find_one({"email": email}) is not None


def _insert_user(db: Database, data: UserCreate) -> str:
    """Save the user with a hashed password and return the new id."""
    try:
        result = db.users.insert_one(
            {
                "name": data.name,
                "email": data.email,
                "password_hash": hash_password(data.password),
            }
        )
    except DuplicateKeyError as error:
        # Another request saved the same email after our quick check.
        raise EmailAlreadyRegisteredError() from error
    return str(result.inserted_id)

Run:

powershell
pytest

You should see 9 passed.

Commit and push:

powershell
git add .
git commit -m "feat: reject login with a wrong password" -m "GREEN: login now checks the password against the stored bcrypt hash and raises InvalidCredentialsError, which the central handler turns into a 401. Added verify_password. Logging in with an unknown email is not handled yet and will be driven by the next test. Used an AI assistant to write the check." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"I never decrypt passwords, because bcrypt hashes can't be reversed. checkpw hashes the password the user typed with the same salt and compares the results."
"The service raises InvalidCredentialsError, and I only added one line to the central status table to get a 401. This is the payoff from the handler I built earlier."
"The commit message says openly that unknown emails aren't handled yet. I'd rather have an honest history than a pretend-complete one."

Run pytest, and when you see 9 passed, say "next". The Refactor step will look at the login code. After that comes the Red test for an unknown email: it should return the same 401 and the same message, so an attacker can't tell which emails have accounts.

next

Step 10: REFACTOR, one lookup helper

I looked at the code and found one real piece of repetition. Both login_user and _email_exists run the same query: "find the user with this email". The next Red test (unknown email) will need that query again, so we give it one name now.

Replace backend\app\services\user_service.py:

python
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.errors import EmailAlreadyRegisteredError, InvalidCredentialsError
from app.schemas import LoginRequest, TokenResponse, UserCreate, UserResponse
from app.security import create_access_token, hash_password, verify_password


def register_user(db: Database, data: UserCreate) -> UserResponse:
    """Create a new user account and return their public details."""
    if _find_user_by_email(db, data.email):
        raise EmailAlreadyRegisteredError()

    user_id = _insert_user(db, data)
    return UserResponse(id=user_id, name=data.name, email=data.email)


def login_user(db: Database, data: LoginRequest) -> TokenResponse:
    """Log a user in and return an access token."""
    user = _find_user_by_email(db, data.email)
    if not verify_password(data.password, user["password_hash"]):
        raise InvalidCredentialsError()
    return TokenResponse(access_token=create_access_token(str(user["_id"])))


def _find_user_by_email(db: Database, email: str) -> dict | None:
    """Return the stored user with this email, or None if there is no such user."""
    return db.users.find_one({"email": email})


def _insert_user(db: Database, data: UserCreate) -> str:
    """Save the user with a hashed password and return the new id."""
    try:
        result = db.users.insert_one(
            {
                "name": data.name,
                "email": data.email,
                "password_hash": hash_password(data.password),
            }
        )
    except DuplicateKeyError as error:
        # Another request saved the same email after our quick check.
        raise EmailAlreadyRegisteredError() from error
    return str(result.inserted_id)

The changes: _email_exists is gone, _find_user_by_email replaces it, and both register_user and login_user use it. The race-condition test still works, because it fakes MongoDB's find_one itself and doesn't care which function calls it.

Don't touch the tests. Run:

powershell
pytest

You must still see 9 passed.

Commit and push:

powershell
git add .
git commit -m "refactor: share one user lookup between register and login" -m "REFACTOR: replaced the email-exists helper with _find_user_by_email, used by both registration and login, instead of repeating the same query. Behavior is unchanged and all tests still pass. Used an AI assistant to suggest the helper." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"I removed duplication only after the same query appeared in two places. I didn't create a helper before I needed one."
"The helper returns the user or None, so each caller decides what a missing user means. Registration treats a found user as an error, and login will treat a missing user as an error."
"My tests didn't change, and the race-condition test still passed. That shows the tests check behavior, not how the code is organized inside."

Say "next" when you see 9 passed. The next cycle is the Red test for an unknown email at login. Right now it would crash with a 500, because user is None. The test will expect the same 401 and the same message as a wrong password, so an attacker can't use the API to find out which emails have accounts.

next

Step 11: RED, login with an unknown email

Right now, logging in with an email nobody registered makes the code try user["password_hash"] on None, which crashes. The user would get a 500 error, and that tells an attacker something. We want the same 401 and the same message as a wrong password.

Add this test to the end of backend\tests\test_auth_login.py:

python
def test_login_rejects_unknown_email(client, registered_user, credentials):
    response = client.post(
        "/api/auth/login", json={**credentials, "email": "nobody@example.com"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"
    assert "access_token" not in response.json()

Run:

powershell
pytest

You should see 1 failed, 9 passed. This time the failure is not an assert line. You will see:

TypeError: 'NoneType' object is not subscriptable

That is the correct red. The crash is the bug. The test client shows Python crashes directly, and in a real server the user would get a 500 error.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for login with an unknown email" -m "RED: logging in with an email that has no account should return 401 with the same message as a wrong password. It fails because the code crashes when no user is found. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"A wrong password and an unknown email must look identical from the outside: same status, same message. If they differ, an attacker can try emails one by one and learn which ones have accounts. This is called user enumeration."
"The test registers a real user first, so the unknown email is tested in a realistic situation where other users exist."
"The failure is a crash and not a failed assert. That is still a valid red. It proves the case isn't handled yet, and it shows me the exact line that breaks."

Run pytest, confirm 1 failed, 9 passed with the TypeError, and say "next". Step 11 GREEN is a small change in login_user.

next

Step 11: GREEN, handle an unknown email

It's a small change. In backend\app\services\user_service.py, replace only the login_user function:

python
def login_user(db: Database, data: LoginRequest) -> TokenResponse:
    """Log a user in and return an access token."""
    user = _find_user_by_email(db, data.email)
    if user is None or not verify_password(data.password, user["password_hash"]):
        raise InvalidCredentialsError()
    return TokenResponse(access_token=create_access_token(str(user["_id"])))

The only change is user is None or in the if line. Python stops reading an or as soon as the first part is true, so when the user is missing it never tries user["password_hash"], and the crash is gone. Both cases raise the same InvalidCredentialsError, so the status and message are identical.

Run:

powershell
pytest

You should see 10 passed.

Commit and push:

powershell
git add .
git commit -m "fix: return 401 when logging in with an unknown email" -m "GREEN: login_user now treats a missing user the same as a wrong password and raises InvalidCredentialsError, so the response is the same 401 and the crash is gone. Used an AI assistant to suggest the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"One condition covers both cases: no such user, or wrong password. Both raise the same error, so the outside world sees identical responses."
"Python's or stops early, so user is None is checked first. That order is what protects the next part from crashing."
"I know one weakness: an unknown email returns slightly faster than a wrong password, because bcrypt isn't run. A careful attacker could measure that. Fixing it means hashing a dummy password in the missing-user case. It's hard to test reliably, so I'd note it as a known limitation and fix it if the project needed that level of hardening."

Run pytest, and when you see 10 passed, say "next". The Refactor step is a quick look, and I expect there is nothing to change. After that, registration and login are finished, and the next feature is protecting endpoints with the token. The first Red test will be that a protected route returns 401 when no token is sent.

next

Step 11: REFACTOR, nothing needed

I checked the code from this cycle. login_user is four lines with one clear condition, and the helper functions are short. Changing anything now would be change for its own sake, so there is no refactor commit this time.

Registration and login are finished. Run pytest once to make sure you're clean and green (10 passed), then we move on.

Step 12: RED, protected routes need a token

Login gives out tokens, but nothing checks them yet. To test that, we need one protected route. We'll add a small GET /api/auth/me that returns the logged-in user. It is not in the assignment's endpoint list, but we need it for two reasons. It gives us a small, safe route to build the token check on before the real event and booking routes exist. And the frontend will use it later to learn who is logged in and whether they are an admin.

Create backend\tests\test_auth_me.py:

python
def test_me_requires_a_token(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"

Run:

powershell
pytest

You should see 1 failed, 10 passed. The new test fails with assert 404 == 401, because the route doesn't exist yet. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for protected route without a token" -m "RED: GET /api/auth/me without an Authorization header should return 401 with the message 'Not authenticated'. It fails because the route does not exist yet. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Login hands out tokens, but a token only matters if the server checks it. So the first rule of protection is the simplest one: no token means no access."
"I need a real route to test against, and /me is the smallest one. It's also useful for the frontend, which needs to know who is logged in."
"The test checks the exact message, so the frontend can rely on it. I'm using 401 because 'we don't know who you are' is what 401 means."

Run pytest, confirm 1 failed, 10 passed with 404 == 401, and say "next". Step 12 GREEN creates a reusable get_current_user dependency, which every protected route will use from now on. For now it will only reject requests that have no token. Reading the token comes in later cycles, each driven by its own test.

next

Step 12: GREEN, reject requests without a token

We write the smallest safe code. The test only needs "no token means 401". We don't know how to read tokens yet, so for now the dependency denies everyone. That is the safe default: the code is locked until a later test teaches it to let valid tokens in.

1. Add a new error to backend\app\errors.py (add at the end of the file):

python
class NotAuthenticatedError(DomainError):
    """Raised when a protected route is called without a valid login token."""

    message = "Not authenticated"

2. Replace backend\app\error_handlers.py:

python
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.errors import (
    DomainError,
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    NotAuthenticatedError,
)

# Which HTTP status each business error should produce.
STATUS_BY_ERROR: dict[type[DomainError], int] = {
    EmailAlreadyRegisteredError: status.HTTP_409_CONFLICT,
    InvalidCredentialsError: status.HTTP_401_UNAUTHORIZED,
    NotAuthenticatedError: status.HTTP_401_UNAUTHORIZED,
}


def register_error_handlers(application: FastAPI) -> None:
    """Turn business errors raised anywhere in the app into clean JSON responses."""

    @application.exception_handler(DomainError)
    async def handle_domain_error(request: Request, error: DomainError):
        code = STATUS_BY_ERROR.get(type(error), status.HTTP_400_BAD_REQUEST)
        return JSONResponse(status_code=code, content={"detail": error.message})

3. Create backend\app\dependencies.py:

python
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.errors import NotAuthenticatedError

# auto_error=False lets us raise our own error with our own message.
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
):
    """Return the logged-in user. Reading tokens is not built yet, so deny everyone."""
    raise NotAuthenticatedError()

4. Replace backend\app\routers\auth.py:

python
from fastapi import APIRouter, Depends, status
from pymongo.database import Database

from app.database import get_db
from app.dependencies import get_current_user
from app.schemas import LoginRequest, TokenResponse, UserCreate, UserResponse
from app.services import user_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(user: UserCreate, db: Database = Depends(get_db)):
    """Create a new user account."""
    return user_service.register_user(db, user)


@router.post("/login", response_model=TokenResponse)
def login(credentials: LoginRequest, db: Database = Depends(get_db)):
    """Log in with email and password and receive an access token."""
    return user_service.login_user(db, credentials)


@router.get("/me", response_model=UserResponse)
def me(current_user=Depends(get_current_user)):
    """Return the details of the logged-in user."""
    return current_user

Run:

powershell
pytest

You should see 11 passed.

Commit and push:

powershell
git add .
git commit -m "feat: add protected /me route that rejects requests without a token" -m "GREEN: added the get_current_user dependency and GET /api/auth/me. The dependency currently denies every request with a 401 and the message 'Not authenticated', because reading tokens will be driven by the next tests. Added NotAuthenticatedError to the central error handling. Used an AI assistant to write the dependency." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"get_current_user is a FastAPI dependency. Any route that needs a logged-in user adds one Depends(get_current_user) argument, and the check happens before the route code runs. Event and booking routes will reuse it."
"I made it deny everyone for now. A security check should fail closed: until I have a test proving a valid token works, nobody gets in. It is safer to be too strict and loosen it with a test than the other way around."
"HTTPBearer(auto_error=False) also adds an Authorize button to FastAPI's /docs page, which I can use to try the API by hand. I turned off its automatic error so my own error handler produces the message."
"The new error plugged into the central handler with one line in the status table. No route needed its own try/except."

Run pytest, and when you see 11 passed, say "next". The Refactor step is a quick look at what we added. After that, the next Red test is the positive case: register, log in, call /api/auth/me with the token, and expect 200 with your own user details.

next

Step 12: REFACTOR, share the test fixtures

The production code from this cycle is fine. The credentials argument in get_current_user is unused for now, but that is deliberate, because the next test will use it.

There is one real problem in the tests. The credentials and registered_user fixtures live inside test_auth_login.py, and the next test, which lives in test_auth_me.py, needs the same setup. We move them to conftest.py, where every test file can use them.

1. Add these two fixtures to the end of backend\tests\conftest.py:

python
@pytest.fixture
def credentials():
    """Email and password of a user that registers in the tests."""
    return {"email": "asha@example.com", "password": "Secret123"}


@pytest.fixture
def registered_user(client, credentials):
    """Create a user through the real API so login has someone to find."""
    response = client.post(
        "/api/auth/register", json={"name": "Asha", **credentials}
    )
    assert response.status_code == 201

2. Replace backend\tests\test_auth_login.py. The fixtures and the import pytest line are gone, and the tests are unchanged:

python
def test_login_returns_access_token(client, registered_user, credentials):
    response = client.post("/api/auth/login", json=credentials)

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_login_rejects_wrong_password(client, registered_user, credentials):
    response = client.post(
        "/api/auth/login", json={**credentials, "password": "WrongPass999"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"
    assert "access_token" not in response.json()


def test_login_rejects_unknown_email(client, registered_user, credentials):
    response = client.post(
        "/api/auth/login", json={**credentials, "email": "nobody@example.com"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"
    assert "access_token" not in response.json()

Run:

powershell
pytest

You must still see 11 passed.

powershell
git add .
git commit -m "refactor: move shared auth test fixtures into conftest" -m "REFACTOR: the credentials and registered_user fixtures are now in conftest.py so login tests and the upcoming /me tests can share them. No test logic changed and all tests still pass. Used an AI assistant to suggest the move." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"I waited until a second test file needed the same setup before moving the fixtures. Moving them earlier would have been guessing."
"I did this while all tests were green, in its own commit, so the history shows a pure refactor. It is separate from the feature work."
Step 13: RED, a valid token gets you in

Now the positive case. Register, log in, call /api/auth/me with the token, and expect your own details.

Add this test to the end of backend\tests\test_auth_me.py:

python
def test_me_returns_the_logged_in_user(client, registered_user, credentials):
    token = client.post("/api/auth/login", json=credentials).json()["access_token"]

    response = client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == credentials["email"]
    assert body["name"] == "Asha"
    assert "id" in body
    assert "password" not in body
    assert "password_hash" not in body

Run:

powershell
pytest

You should see 1 failed, 11 passed. The new test fails with assert 401 == 200, because get_current_user still denies everyone, even with a perfectly valid token. That is the correct red.

powershell
git add .
git commit -m "test: add failing test for /me with a valid token" -m "RED: a user who registers, logs in and sends the token in the Authorization header should get 200 with their own id, name and email, and no password data. It fails because the dependency still rejects every request. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The test goes through the whole real flow: register, login, then use the token. It proves that the token the server hands out is one the server accepts."
"It checks both password and password_hash are absent. The stored document has a hash, and I want a test that fails if it ever leaks into a response."
"The failing result is a 401 for a valid token. That shows the earlier 'deny everyone' choice was only temporary, and this test is what removes it."

Run pytest, confirm 1 failed, 11 passed with 401 == 200, and say "next". Step 13 GREEN reads the token, checks its signature and expiry, and loads the user from the database.

next

Step 13: GREEN, read the token and load the user

We write only what the test needs. The dependency now reads the token, checks its signature and expiry, and loads the user from the database. Bad tokens and deleted users are not handled yet, and the next Red tests will drive those.

1. Add this function to the end of backend\app\security.py:

python
def decode_access_token(token: str) -> str:
    """Check the token's signature and expiry, and return the user id inside it."""
    claims = jwt.decode(
        token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm]
    )
    return claims["sub"]

2. Replace backend\app\dependencies.py:

python
from bson import ObjectId
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pymongo.database import Database

from app.database import get_db
from app.errors import NotAuthenticatedError
from app.schemas import UserResponse
from app.security import decode_access_token

# auto_error=False lets us raise our own error with our own message.
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Database = Depends(get_db),
) -> UserResponse:
    """Return the logged-in user, based on the token in the Authorization header."""
    if credentials is None:
        raise NotAuthenticatedError()

    user_id = decode_access_token(credentials.credentials)
    user = db.users.find_one({"_id": ObjectId(user_id)})
    return UserResponse(id=str(user["_id"]), name=user["name"], email=user["email"])

Run:

powershell
pytest

You should see 12 passed.

Commit and push:

powershell
git add .
git commit -m "feat: authenticate requests with a valid JWT" -m "GREEN: get_current_user now decodes the bearer token, checks its signature and expiry, and loads the user from MongoDB, so GET /api/auth/me returns the logged-in user. Tampered or expired tokens and users that no longer exist are not handled yet and will be driven by the next tests. Used an AI assistant to write the dependency and the decode function." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"jwt.decode does two checks for me: it verifies the signature with my secret key, so a changed token fails, and it checks the exp time, so an old token fails."
"I pass algorithms=[...] explicitly. If I let the token choose its own algorithm, an attacker could pick a weak one. Fixing the algorithm on the server side closes that door."
"The dependency loads the user from the database on every request. So if a user is deleted, their old token stops working as soon as I handle the missing-user case."
"The commit message lists what is not done yet. Right now a garbage token would crash with a 500 instead of a clean 401, and the next failing test will fix that. It still fails closed, because nobody gets in, but the response is not clean yet."

Run pytest, and when you see 12 passed, say "next". The Refactor step is a quick look. After that comes the Red test for a tampered or garbage token: it should return a clean 401 with Not authenticated, not a crash.

next

Step 13: REFACTOR, nothing needed

I checked the code from this cycle:

decode_access_token is five lines and does one job.
get_current_user is short, and its steps read in order: no token, decode, load user.
Two places build a UserResponse from user data, but their inputs differ (a saved id versus a database document). A shared helper for two lines would make the code harder to follow.

So there is no refactor commit this time. The UserResponse question may come back when the code asks for it.

Step 14: RED, a garbage token must give a clean 401

Right now a nonsense token crashes the server, because jwt.decode raises an error that nobody catches. A real user would get a 500, and that is wrong. A bad token is the caller's problem, so it should be a clean 401.

Add this test to the end of backend\tests\test_auth_me.py:

python
def test_me_rejects_a_garbage_token(client):
    response = client.get(
        "/api/auth/me", headers={"Authorization": "Bearer not-a-real-token"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"

Run:

powershell
pytest

You should see 1 failed, 12 passed. Like the unknown email test, the failure is a crash, not an assert line. You will see something like:

jwt.exceptions.DecodeError: Not enough segments

That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for /me with a garbage token" -m "RED: a request with a malformed bearer token should return 401 with the message 'Not authenticated'. It fails because the token library raises an error that nothing catches, which would be a 500 for a real user. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Anyone can send anything in the Authorization header. A bad token is an expected input from a client, and it must never crash the server or leak an error trace."
"I start with the simplest bad token, a random string. The next Green will catch the library's general 'invalid token' error, which also covers tampered and expired tokens. I'll then add tests for those two cases to prove the single catch covers them."
"The test checks the same message as the no-token case. From outside, 'no token' and 'bad token' look the same, so a client never learns why it was refused."

Run pytest, confirm 1 failed, 12 passed with the DecodeError, and say "next" for Step 14 GREEN.

next

Step 14: GREEN, turn bad tokens into a clean 401

The fix is small. We catch the token library's errors where the token is decoded, and raise our own NotAuthenticatedError. The central handler from earlier already turns that into a 401.

Replace only the decode_access_token function in backend\app\security.py, and add one import line at the top of the file:

python
from app.errors import NotAuthenticatedError
python
def decode_access_token(token: str) -> str:
    """Check the token's signature and expiry, and return the user id inside it."""
    try:
        claims = jwt.decode(
            token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm]
        )
    except jwt.PyJWTError as error:
        # Malformed, tampered or expired tokens all end up here.
        raise NotAuthenticatedError() from error
    return claims["sub"]

Run:

powershell
pytest

You should see 13 passed.

Commit and push:

powershell
git add .
git commit -m "fix: return 401 for malformed or invalid tokens" -m "GREEN: decode_access_token now catches the JWT library's errors and raises NotAuthenticatedError, so a bad token gets the same clean 401 as a missing one instead of a crash. Used an AI assistant to suggest the error handling." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"PyJWTError is the parent of all token errors in the library: malformed, wrong signature and expired. One except covers all of them, and every case gives the same 401 message."
"I put the catch where the token is decoded, so the dependency stays short and any future code that decodes tokens gets the same protection."
"raise ... from error keeps the original error attached for debugging, but the client only sees Not authenticated."

Run pytest, and when you see 13 passed, say "next". The Refactor step is a quick look. After that I want to add two more tests, for a tampered token and an expired token. I'll be upfront that they will not be red, because this Green already covers them. They are "characterization tests": they lock in behavior that already works, so nobody can break it later. For security rules like these, that is worth doing, and I'll show you how to explain it honestly in the interview.

next

Step 14: REFACTOR, nothing needed

I checked the code from this cycle. decode_access_token is one try/except with a clear comment, and get_current_user didn't change. There is nothing to simplify, so there is no refactor commit this time.

Step 15: lock in expired and tampered tokens

This step is different from the others, and I want to be honest about it. The two tests below will pass the moment you write them, because the except jwt.PyJWTError from the last Green already covers both cases. These are characterization tests: they don't drive new code, they pin down behavior that already works so nobody can break it later by accident. For security rules, that is worth having.

Since a test that has never failed can't be trusted, we prove it can fail with a quick experiment after writing them.

1. Add these imports at the top of backend\tests\test_auth_me.py:

python
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.config import settings

2. Add this at the end of the file:

python
def make_token(secret: str, expires_in: timedelta) -> str:
    """Build a token for tests, with any signing secret and expiry we choose."""
    claims = {
        "sub": "a" * 24,
        "exp": datetime.now(timezone.utc) + expires_in,
    }
    return jwt.encode(claims, secret, algorithm=settings.jwt_algorithm)


@pytest.mark.parametrize(
    "secret, expires_in",
    [
        (settings.jwt_secret_key, timedelta(minutes=-1)),  # expired
        ("x" * 32, timedelta(hours=1)),  # signed with a different secret
    ],
    ids=["expired", "wrong-signature"],
)
def test_me_rejects_expired_or_forged_tokens(client, secret, expires_in):
    token = make_token(secret, expires_in)

    response = client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"

Run:

powershell
pytest

You should see 15 passed (two new results, one per case).

3. Prove the tests can fail. Temporarily weaken the security code. In backend\app\security.py, change the jwt.decode(...) call inside decode_access_token to this:

python
        claims = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
            options={"verify_signature": False, "verify_exp": False},
        )

Run pytest. Now both new tests must fail. That shows they really guard the rule. Then undo the experiment:

powershell
git restore app\security.py
pytest

You must be back to 15 passed.

4. Commit and push. Make sure git status shows only the test file changed:

powershell
git add .
git commit -m "test: lock in rejection of expired and wrongly signed tokens" -m "Characterization tests: these pass immediately because the earlier fix already catches every JWT error. They protect the rule from regressions. Verified they can fail by temporarily disabling signature and expiry checks, then reverting. Used an AI assistant to write the tests." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Not every test comes from a red step. Once a security rule exists, I add tests that pin it down. I said so in the commit message and didn't pretend it was red-green."
"A test that has never failed might test nothing. So I broke the code on purpose, watched both tests fail, and then reverted. Breaking code on purpose to check the tests is called mutation testing."
"The expired token is made with a real past expiry, and the forged token is signed with a different secret. They cover two different attacks: using an old token and making up your own."
"I used parametrize again, so the two cases share one test body but report separately."

Say "next" when you see 15 passed again after the revert. The next cycle handles the last gap in the token code: a valid token for a user who no longer exists, which currently crashes. After that, authentication is done and we move to events, starting with admin roles.

next

Before this step, check that git status is clean and pytest shows 15 passed. That means the experiment from last time was fully undone.

Step 16: RED, a valid token for a deleted user

A token is valid until it expires, even if the account behind it is gone. Right now, if a user is deleted, their old token passes the signature check, then db.users.find_one returns None, and the code crashes on user["_id"]. The test creates exactly that situation.

Add this test to the end of backend\tests\test_auth_me.py:

python
def test_me_rejects_token_of_a_deleted_user(
    client, db, registered_user, credentials
):
    token = client.post("/api/auth/login", json=credentials).json()["access_token"]
    db.users.delete_many({})

    response = client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"

Run:

powershell
pytest

You should see 1 failed, 15 passed. The failure is a crash, like the unknown email case:

TypeError: 'NoneType' object is not subscriptable

That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for a valid token of a deleted user" -m "RED: a correctly signed, unexpired token whose user no longer exists should get 401 with 'Not authenticated'. It fails because the lookup returns nothing and the code crashes on it. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"A token proves who the user was when it was issued. It doesn't prove the user still exists. So on every request I look the user up again, and this test covers the case where that lookup finds nothing."
"The test creates the situation honestly: log in to get a real token, then delete the user straight from the test database."
"The result for the client is the same 401 as for any other bad token. They don't learn that the account was deleted."

Run pytest, confirm 1 failed, 15 passed with the TypeError, and say "next" for Step 16 GREEN. After that, authentication is complete.

next

Step 16: GREEN, reject a user that no longer exists

The fix is one check. In backend\app\dependencies.py, replace only the get_current_user function:

python
def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Database = Depends(get_db),
) -> UserResponse:
    """Return the logged-in user, based on the token in the Authorization header."""
    if credentials is None:
        raise NotAuthenticatedError()

    user_id = decode_access_token(credentials.credentials)
    user = db.users.find_one({"_id": ObjectId(user_id)})
    if user is None:
        raise NotAuthenticatedError()
    return UserResponse(id=str(user["_id"]), name=user["name"], email=user["email"])

The only new lines are the if user is None: check and its raise. Everything else stays the same.

Run:

powershell
pytest

You should see 16 passed.

Commit and push:

powershell
git add .
git commit -m "fix: return 401 when the token's user no longer exists" -m "GREEN: get_current_user now raises NotAuthenticatedError when the user id in a valid token is not found in the database, instead of crashing. Used an AI assistant to suggest the check." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Every request re-checks the database, so deleting a user takes effect immediately. A purely stateless token check could not do that until the token expired."
"The cost is one database lookup per request. For this app that is fine, and I get immediate revocation for it. A large system might cache the lookup instead."
"It's the same error and message as every other bad-token case, so the client sees one consistent 401."

Run pytest, and when you see 16 passed, say "next". The Refactor step is a quick look at get_current_user, which now has two separate checks that both raise the same error. After that, authentication is complete and we start events. The first thing events need is the admin role, so the next Red test will check that a newly registered user gets the role user and not admin.

next

Step 16: REFACTOR, nothing needed

I looked at get_current_user. It has two guard clauses, "no token" and "no such user", and each one raises right away. That is the clearest shape for this code. Merging them into one condition would make it harder to read, so there is no refactor commit.

One thing to expect: UserResponse is built from a database document in two places, register_user and get_current_user. Next step adds a role field, so that duplication will start to matter. We'll fix it in the refactor step of that cycle, when a test is protecting us.

Authentication is now complete: register, login, protected routes, and clean 401s for every bad-token case.

Step 17: RED, new users get the role "user"

The assignment says some endpoints are "Admin only", so every user needs a role. The safe default is that everyone who registers is a normal user. The test checks the registration response.

Add this test to backend\tests\test_auth_register.py, right after test_register_creates_user_and_returns_201:

python
def test_register_gives_new_users_the_user_role(client, payload):
    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 201
    assert response.json()["role"] == "user"

Run:

powershell
pytest

You should see 1 failed, 16 passed. The new test fails with KeyError: 'role', because the response has no role field yet. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for the default user role" -m "RED: a newly registered user should come back with the role 'user'. It fails because users have no role yet. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Admin-only endpoints need a way to tell admins from normal users, so I store a role on each user. The default must be the least powerful role, user, so nobody gets extra rights by accident."
"Role checks come later. First I give users a role, then I add a test that blocks normal users from admin routes."
"I'm also planning a test that a client can't make themselves admin by sending "role": "admin" when registering. That is a common security hole, and I want a test that proves it's closed."

Run pytest, confirm 1 failed, 16 passed with KeyError: 'role', and say "next" for Step 17 GREEN.

next

Step 17: GREEN, give every user a role

Three small changes. The test needs role in the response, and storing it in the database makes it real. get_current_user also builds a UserResponse, so it must pass the role too, or /api/auth/me would break.

1. In backend\app\schemas.py, replace only UserResponse:

python
class UserResponse(BaseModel):
    """Data we send back. It deliberately has no password field."""

    id: str
    name: str
    email: str
    role: str

2. In backend\app\services\user_service.py, replace register_user and _insert_user:

python
def register_user(db: Database, data: UserCreate) -> UserResponse:
    """Create a new user account and return their public details."""
    if _find_user_by_email(db, data.email):
        raise EmailAlreadyRegisteredError()

    user_id = _insert_user(db, data)
    return UserResponse(id=user_id, name=data.name, email=data.email, role="user")
python
def _insert_user(db: Database, data: UserCreate) -> str:
    """Save the user with a hashed password and return the new id."""
    try:
        result = db.users.insert_one(
            {
                "name": data.name,
                "email": data.email,
                "password_hash": hash_password(data.password),
                "role": "user",
            }
        )
    except DuplicateKeyError as error:
        # Another request saved the same email after our quick check.
        raise EmailAlreadyRegisteredError() from error
    return str(result.inserted_id)

3. In backend\app\dependencies.py, change the last line of get_current_user:

python
    return UserResponse(
        id=str(user["_id"]),
        name=user["name"],
        email=user["email"],
        role=user["role"],
    )

Run:

powershell
pytest

You should see 17 passed.

If you registered any users by hand in your real (non-test) database earlier, they have no role and /api/auth/me would crash for them. Tests use their own database, so this doesn't affect pytest. The simplest fix is to delete those test users and register again.

Commit and push:

powershell
git add .
git commit -m "feat: give every new user the role 'user'" -m "GREEN: users are now saved with role 'user' and the role is returned by register and /api/auth/me. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The role is set by the server and never read from the request. UserCreate has no role field, so a client can't register themselves as admin. I'll add a test that sends "role": "admin" anyway, to lock that in."
"I changed three places because the role has to be saved, returned at registration, and returned by /me. Needing to touch three places is a hint that there's duplication, and I'll clean it up in the refactor step now that tests protect me."
"user["role"] fails loudly if a user has no role. I prefer that to silently guessing a default for an account that might be broken."

Run pytest, and when you see 17 passed, say "next". The Refactor step removes the duplicated UserResponse building, which I promised in the last step. After that, the Red test is the one that proves a client can't make themselves admin at registration.

next

Step 17: REFACTOR, build UserResponse in one place

As promised, UserResponse is built in two places: register_user and get_current_user. Adding role meant editing both. We'll make one function that turns a database document into a UserResponse.

1. Replace backend\app\services\user_service.py:

python
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.errors import EmailAlreadyRegisteredError, InvalidCredentialsError
from app.schemas import LoginRequest, TokenResponse, UserCreate, UserResponse
from app.security import create_access_token, hash_password, verify_password


def register_user(db: Database, data: UserCreate) -> UserResponse:
    """Create a new user account and return their public details."""
    if _find_user_by_email(db, data.email):
        raise EmailAlreadyRegisteredError()

    return to_user_response(_insert_user(db, data))


def login_user(db: Database, data: LoginRequest) -> TokenResponse:
    """Log a user in and return an access token."""
    user = _find_user_by_email(db, data.email)
    if user is None or not verify_password(data.password, user["password_hash"]):
        raise InvalidCredentialsError()
    return TokenResponse(access_token=create_access_token(str(user["_id"])))


def to_user_response(user: dict) -> UserResponse:
    """Turn a stored user document into the public details we may send out."""
    return UserResponse(
        id=str(user["_id"]),
        name=user["name"],
        email=user["email"],
        role=user["role"],
    )


def _find_user_by_email(db: Database, email: str) -> dict | None:
    """Return the stored user with this email, or None if there is no such user."""
    return db.users.find_one({"email": email})


def _insert_user(db: Database, data: UserCreate) -> dict:
    """Save the user with a hashed password and return the saved document."""
    document = {
        "name": data.name,
        "email": data.email,
        "password_hash": hash_password(data.password),
        "role": "user",
    }
    try:
        db.users.insert_one(document)  # MongoDB adds the "_id" to this dict.
    except DuplicateKeyError as error:
        # Another request saved the same email after our quick check.
        raise EmailAlreadyRegisteredError() from error
    return document

2. Replace backend\app\dependencies.py:

python
from bson import ObjectId
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pymongo.database import Database

from app.database import get_db
from app.errors import NotAuthenticatedError
from app.schemas import UserResponse
from app.security import decode_access_token
from app.services.user_service import to_user_response

# auto_error=False lets us raise our own error with our own message.
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Database = Depends(get_db),
) -> UserResponse:
    """Return the logged-in user, based on the token in the Authorization header."""
    if credentials is None:
        raise NotAuthenticatedError()

    user_id = decode_access_token(credentials.credentials)
    user = db.users.find_one({"_id": ObjectId(user_id)})
    if user is None:
        raise NotAuthenticatedError()
    return to_user_response(user)

Don't touch the tests. Run:

powershell
pytest

You must still see 17 passed.

powershell
git add .
git commit -m "refactor: build the public user response in one function" -m "REFACTOR: to_user_response is now the only place that turns a stored user into a UserResponse, used by registration and by get_current_user. Adding a field later means one edit. Behavior is unchanged and all tests still pass. Used an AI assistant to suggest the helper." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Adding role showed me the same mapping in two places, so I removed the duplication right after the feature was green. Now a new field means one edit."
"insert_one adds the _id to the dictionary I pass in, so I return that same dictionary and the mapper can use it directly."
Step 18: lock in that a client can't make themselves admin

Like Step 15, this test will pass immediately, because UserCreate has no role field, so Pydantic ignores a role sent by the client. It is a characterization test for a serious security rule. Add this to backend\tests\test_auth_register.py, after the role test:

python
def test_register_ignores_a_role_sent_by_the_client(client, db, payload):
    payload["role"] = "admin"

    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 201
    assert response.json()["role"] == "user"
    assert db.users.find_one({"email": payload["email"]})["role"] == "user"

Run pytest. You should see 18 passed.

Prove it can fail. Your refactor is committed, so you can safely break things. Make these two temporary changes, which mimic the classic bug of trusting the client's role:

In schemas.py, add role: str = "user" as the last field of UserCreate.
In user_service.py, inside _insert_user, change "role": "user", to "role": data.role,.

Run pytest. The new test must fail. Then undo:

powershell
git restore app\schemas.py app\services\user_service.py
pytest

You must see 18 passed again.

powershell
git add .
git commit -m "test: lock in that clients cannot choose their own role" -m "Characterization test: it passes immediately because UserCreate has no role field, so a role sent by the client is ignored. Verified it can fail by temporarily accepting the role from the request, then reverting. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"This attack is called mass assignment: a client sends an extra field like role: admin and a careless server saves it. My schema only lists the fields I allow, and the server sets the role itself."
"The test checks both the response and the stored document, so it catches a server that says 'user' but saves 'admin'."
"I broke the code on purpose to see the test fail, then reverted. I do that for security tests, since a test that has never failed may check nothing."

Say "next" when you see 18 passed again. Now we start events. The first Red test is that a normal user calling POST /api/events gets 403 Forbidden, so it also drives the admin-only check. We'll also need a safe way to create an admin account, and I'll show you that when we get there.

next

Step 19: RED, normal users can't create events

Now we start events. The first rule is the one that protects them: only admins can create an event. There are two different errors here, and I'll show you both in the test names:

No token gives 401: "we don't know who you are."
Logged in but not an admin gives 403: "we know who you are, and you're not allowed."

This step tests the second one.

1. Add two fixtures to the end of backend\tests\conftest.py, and add this import at the top of the file:

python
from datetime import datetime, timedelta, timezone
python
@pytest.fixture
def user_headers(client, registered_user, credentials):
    """Authorization header for a logged-in normal user."""
    token = client.post("/api/auth/login", json=credentials).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def event_payload():
    """A valid request body for creating an event, 30 days from now."""
    return {
        "code": "EVT001",
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "starts_at": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
        "ticket_price": 499.0,
        "seats_available": 100,
    }

2. Create backend\tests\test_events_create.py:

python
def test_normal_user_cannot_create_an_event(client, user_headers, event_payload):
    response = client.post("/api/events", json=event_payload, headers=user_headers)

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"

Run:

powershell
pytest

You should see 1 failed, 18 passed. The new test fails with assert 404 == 403, because the /api/events route doesn't exist yet. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test that normal users cannot create events" -m "RED: a logged-in user with the role 'user' calling POST /api/events should get 403 with the message 'Admin access required'. It fails because the events route does not exist yet. Added shared fixtures for user auth headers and a valid event body. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"I start events with the permission rule, before any event logic. Security rules are easiest to get right when they're the first thing a route does."
"The test sends a fully valid event body, so the 403 can only be about the role. If I had sent a bad body, a 422 might hide a missing permission check."
"401 and 403 mean different things. 401 is 'log in first' and 403 is 'you're logged in but not allowed'. The frontend handles them differently: 401 sends you to the login page and 403 shows a 'not allowed' message."
"I put the event body in a shared fixture because every event test will need it."

Run pytest, confirm 1 failed, 18 passed with 404 == 403, and say "next". Step 19 GREEN adds a require_admin dependency that fails closed, like we did with /me. For now it rejects everyone with a 403. The next Red test, an admin creating an event, will teach it to let admins through. I'll also show you the safe way to create an admin account then.

next

Step 19: GREEN, only admins may create events

We follow the plan from last time. The new require_admin dependency first checks that the user is logged in, so a missing token still gives a 401. After that it denies everyone with a 403. It fails closed, like get_current_user did, until a test proves that admins get through.

1. Add this to the end of backend\app\errors.py:

python
class AdminRequiredError(DomainError):
    """Raised when a logged-in user without the admin role tries an admin action."""

    message = "Admin access required"

2. Replace backend\app\error_handlers.py:

python
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.errors import (
    AdminRequiredError,
    DomainError,
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    NotAuthenticatedError,
)

# Which HTTP status each business error should produce.
STATUS_BY_ERROR: dict[type[DomainError], int] = {
    EmailAlreadyRegisteredError: status.HTTP_409_CONFLICT,
    InvalidCredentialsError: status.HTTP_401_UNAUTHORIZED,
    NotAuthenticatedError: status.HTTP_401_UNAUTHORIZED,
    AdminRequiredError: status.HTTP_403_FORBIDDEN,
}


def register_error_handlers(application: FastAPI) -> None:
    """Turn business errors raised anywhere in the app into clean JSON responses."""

    @application.exception_handler(DomainError)
    async def handle_domain_error(request: Request, error: DomainError):
        code = STATUS_BY_ERROR.get(type(error), status.HTTP_400_BAD_REQUEST)
        return JSONResponse(status_code=code, content={"detail": error.message})

3. Add this function to the end of backend\app\dependencies.py, and add AdminRequiredError to the existing errors import line (from app.errors import AdminRequiredError, NotAuthenticatedError):

python
def require_admin(
    current_user: UserResponse = Depends(get_current_user),
) -> UserResponse:
    """Allow only admins. The role check is not built yet, so deny everyone."""
    raise AdminRequiredError()

4. Create backend\app\routers\events.py:

python
from fastapi import APIRouter, Depends, status

from app.dependencies import require_admin

router = APIRouter(prefix="/api", tags=["events"])


@router.post(
    "/events",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_event():
    """Create an event. Admin only. Saving events is not built yet."""
    return {}

5. Replace backend\app\main.py:

python
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import ensure_indexes, get_db
from app.error_handlers import register_error_handlers
from app.routers import auth, events, health


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Run setup once when the server starts."""
    ensure_indexes(get_db())
    yield


def create_app() -> FastAPI:
    """Build the FastAPI application and register all routers."""
    application = FastAPI(title="Event Ticket Booking API", lifespan=lifespan)
    register_error_handlers(application)
    application.include_router(health.router)
    application.include_router(auth.router)
    application.include_router(events.router)
    return application


app = create_app()

Run:

powershell
pytest

You should see 19 passed.

Commit and push:

powershell
git add .
git commit -m "feat: add admin-only guard on the create event route" -m "GREEN: POST /api/events now depends on require_admin. It checks that the caller is logged in and then denies everyone with 403 'Admin access required', because letting admins through will be driven by the next test. Added AdminRequiredError to the central error handling. Used an AI assistant to write the dependency and router." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"require_admin is built on top of get_current_user. FastAPI runs the login check first, so no token gives 401, and only then does the role check run. Each dependency does one job."
"I put it in the route decorator with dependencies=[...], so it's visible at the top of the route that the route is admin-only, and the function body doesn't have to use it."
"It denies everyone for now. A permission check should fail closed: nobody gets in until a test proves who should."
"The route returns an empty placeholder, because this commit is about the guard. Saving events comes from later tests."

Run pytest, and when you see 19 passed, say "next". The Refactor step is a quick look. After that, the Red test is an admin creating an event, which needs an admin account. There is no safe public way to register an admin, so in the test we make a normal user and change the role straight in the test database. For real use later, I'll show you a small command-line script that promotes a user to admin.

PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend> pytest
ImportError while loading conftest 'C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend\tests\conftest.py'.
tests\conftest.py:7: in <module>
    from app.main import app
app\main.py:7: in <module>
    from app.routers import auth, events, health
app\routers\events.py:3: in <module>
    from app.dependencies import require_admin
E   ImportError: cannot import name 'require_admin' from 'app.dependencies' (C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend\app\dependencies.py)
PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend>

The error means app\dependencies.py doesn't have the require_admin function. Most likely the edit from part 3 of the last step wasn't saved, or it went into a different file. The quickest fix is to replace the whole file, so nothing depends on a partial edit.

Replace backend\app\dependencies.py with this:

python
from bson import ObjectId
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pymongo.database import Database

from app.database import get_db
from app.errors import AdminRequiredError, NotAuthenticatedError
from app.schemas import UserResponse
from app.security import decode_access_token
from app.services.user_service import to_user_response

# auto_error=False lets us raise our own error with our own message.
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Database = Depends(get_db),
) -> UserResponse:
    """Return the logged-in user, based on the token in the Authorization header."""
    if credentials is None:
        raise NotAuthenticatedError()

    user_id = decode_access_token(credentials.credentials)
    user = db.users.find_one({"_id": ObjectId(user_id)})
    if user is None:
        raise NotAuthenticatedError()
    return to_user_response(user)


def require_admin(
    current_user: UserResponse = Depends(get_current_user),
) -> UserResponse:
    """Allow only admins. The role check is not built yet, so deny everyone."""
    raise AdminRequiredError()

Save the file, then run:

powershell
pytest

You should see 19 passed.

If you get a different import error next, it will probably be one of these, because they come from the same step:

cannot import name 'AdminRequiredError' from 'app.errors': the class from part 1 is missing at the end of backend\app\errors.py.
cannot import name 'AdminRequiredError' from 'app.error_handlers' or a KeyError-style problem: error_handlers.py wasn't replaced with the version from part 2.

Paste the new error if one shows up, and I'll point at the exact file.

Once 19 passed shows, commit and push with the same commit command as in my last message, then say "next".

next

If you haven't yet committed the Green step from before the import error, do that first:

powershell
git add .
git commit -m "feat: add admin-only guard on the create event route" -m "GREEN: POST /api/events now depends on require_admin. It checks that the caller is logged in and then denies everyone with 403 'Admin access required', because letting admins through will be driven by the next test. Added AdminRequiredError to the central error handling. Used an AI assistant to write the dependency and router." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push
Step 19: REFACTOR, nothing needed

I checked the code from this cycle. require_admin is a short function that reuses get_current_user, the router is a placeholder, and the new error followed the existing pattern with one line in the status table. There is nothing to clean, so there is no refactor commit.

Step 20: RED, an admin is allowed in

Now the test that teaches require_admin to let admins through. There is no safe public way to register an admin, so the test creates a normal user through the real API and then promotes them directly in the test database. We keep this step small. The test only checks that an admin gets past the guard (201). Saving the event and returning its details gets its own cycle right after.

1. Add this fixture to the end of backend\tests\conftest.py:

python
@pytest.fixture
def admin_headers(client, db):
    """Authorization header for a logged-in admin."""
    admin = {"email": "admin@example.com", "password": "AdminPass123"}
    client.post("/api/auth/register", json={"name": "Admin", **admin})
    db.users.update_one({"email": admin["email"]}, {"$set": {"role": "admin"}})
    token = client.post("/api/auth/login", json=admin).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

2. Add this test to the end of backend\tests\test_events_create.py:

python
def test_admin_can_create_an_event(client, admin_headers, event_payload):
    response = client.post("/api/events", json=event_payload, headers=admin_headers)

    assert response.status_code == 201

Run:

powershell
pytest

You should see 1 failed, 19 passed. The new test fails with assert 403 == 201, because require_admin still denies everyone, admins included. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test that an admin can create an event" -m "RED: a logged-in user whose role is admin should get 201 from POST /api/events. It fails because require_admin still denies everyone. The admin is made by registering a user and promoting them in the test database. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Anyone can register, but nobody can make themselves admin through the API. So the test promotes the user directly in the database, which is what a real operator would do. I'll add a small command-line script for that later."
"The role is read from the database on every request, not stored in the token. So promoting a user takes effect immediately, and demoting an admin does too, without waiting for their token to expire."
"This test only checks the guard. It asserts a 201 and nothing about the body, because saving an event is a separate behavior that gets its own failing test."

Run pytest, confirm 1 failed, 19 passed with 403 == 201, and say "next". Step 20 GREEN is a one-line role check in require_admin.

next

Step 20: GREEN, let admins through

It's a small change. In backend\app\dependencies.py, replace only the require_admin function:

python
def require_admin(
    current_user: UserResponse = Depends(get_current_user),
) -> UserResponse:
    """Allow only admins. Everyone else gets a 403."""
    if current_user.role != "admin":
        raise AdminRequiredError()
    return current_user

The function now checks the role, and it returns the user so a route can use it if it needs to know who the admin is. The earlier test still passes, because a normal user's role is user and gets the same 403 as before.

Run:

powershell
pytest

You should see 20 passed.

Commit and push:

powershell
git add .
git commit -m "feat: allow admins through the admin guard" -m "GREEN: require_admin now lets users with the role 'admin' continue and still rejects everyone else with 403 'Admin access required'. Used an AI assistant to write the check." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The guard compares the role to admin and rejects everything else. I wrote it as 'reject unless admin', not 'allow if admin', so an unknown or missing role is also rejected. That is a safer default."
"Both tests now guard the rule from opposite sides: a normal user gets 403 and an admin gets 201. If someone breaks the check in either direction, one of them fails."
"The role comes from the database record that get_current_user loads on every request, so the check always uses the latest role."

Run pytest, and when you see 20 passed, say "next". The Refactor step is a quick look. After that comes the cycle that gives POST /api/events its real behavior: the Red test will check that the response contains the saved event, with an id, the code, name, venue, category, date, price and seats, and that the event really is in the database.

next

Step 20: REFACTOR, nothing needed

I checked the code from this cycle. require_admin is five lines with one clear condition, and the two tests guard it from both sides (normal user gets 403, admin gets 201). There is nothing to clean, so there is no refactor commit. Make sure your Green commit is pushed.

Step 21: RED, a created event is saved and returned

Right now POST /api/events lets admins through but does nothing else: it returns an empty {} and saves nothing. This test describes the real behavior. The response must contain the new event with its id, and the event must really be in the database.

Add this import at the top of backend\tests\test_events_create.py:

python
from datetime import datetime

Then add this test to the end of the file:

python
def test_created_event_is_returned_and_saved(
    client, db, admin_headers, event_payload
):
    response = client.post("/api/events", json=event_payload, headers=admin_headers)

    assert response.status_code == 201
    body = response.json()
    assert body["id"]
    for field in ("code", "name", "venue", "category", "ticket_price", "seats_available"):
        assert body[field] == event_payload[field]
    assert datetime.fromisoformat(body["starts_at"]) == datetime.fromisoformat(
        event_payload["starts_at"]
    )
    assert db.events.count_documents({"code": event_payload["code"]}) == 1

I compare starts_at as real dates and not as text, because the server may write the same moment in a slightly different format (for example Z instead of +00:00).

Run:

powershell
pytest

You should see 1 failed, 20 passed. The new test fails with KeyError: 'id', because the response is currently an empty {}. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test that a created event is returned and saved" -m "RED: POST /api/events as an admin should return the new event with an id and all its fields, and the event should exist in the database. It fails because the route currently returns an empty body and saves nothing. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The test checks two separate things: what the API says (the response body) and what the API did (a document in the database). A response alone can hide a bug where nothing was saved."
"Dates are compared as dates and not as text. The same moment can be written in different formats, and I don't want a test that fails over formatting."
"The test asserts every field the assignment lists: code, name, venue, category, date and time, ticket price and seats available, plus the unique id."
"It still uses the shared event_payload fixture, so every future event test starts from the same valid body."

Run pytest, confirm 1 failed, 20 passed with KeyError: 'id', and say "next". Step 21 GREEN adds the event schemas, an event service that saves to MongoDB, and a real create route. Rules like a unique event code, a positive price and no past dates come later, each with its own failing test.

next

Step 21: GREEN, save the event and return it

We write only what the test needs: a schema for the incoming event, a schema for the response, a service that saves to MongoDB, and a real route. Rules like a unique code, a positive price and no past dates come later, each driven by its own failing test.

1. Replace backend\app\schemas.py (the whole file, so nothing is missed):

python
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    """Data the client sends to register."""

    name: str
    email: EmailStr
    password: str = Field(min_length=8)


class UserResponse(BaseModel):
    """Data we send back. It deliberately has no password field."""

    id: str
    name: str
    email: str
    role: str


class LoginRequest(BaseModel):
    """Data the client sends to log in."""

    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """The access token we hand back after a successful login."""

    access_token: str
    token_type: str = "bearer"


class EventCreate(BaseModel):
    """Data an admin sends to create an event."""

    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price: float
    seats_available: int


class EventResponse(BaseModel):
    """An event as we send it back, including its unique id."""

    id: str
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price: float
    seats_available: int

2. Create backend\app\services\event_service.py:

python
from pymongo.database import Database

from app.schemas import EventCreate, EventResponse


def create_event(db: Database, data: EventCreate) -> EventResponse:
    """Save a new event and return it with its generated id."""
    document = data.model_dump()
    db.events.insert_one(document)  # MongoDB adds the "_id" to this dict.
    return to_event_response(document)


def to_event_response(event: dict) -> EventResponse:
    """Turn a stored event document into the details we send out."""
    return EventResponse(
        id=str(event["_id"]),
        code=event["code"],
        name=event["name"],
        venue=event["venue"],
        category=event["category"],
        starts_at=event["starts_at"],
        ticket_price=event["ticket_price"],
        seats_available=event["seats_available"],
    )

3. Replace backend\app\routers\events.py:

python
from fastapi import APIRouter, Depends, status
from pymongo.database import Database

from app.database import get_db
from app.dependencies import require_admin
from app.schemas import EventCreate, EventResponse
from app.services import event_service

router = APIRouter(prefix="/api", tags=["events"])


@router.post(
    "/events",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_event(event: EventCreate, db: Database = Depends(get_db)):
    """Create an event. Admin only."""
    return event_service.create_event(db, event)

Run:

powershell
pytest

You should see 21 passed.

Commit and push:

powershell
git add .
git commit -m "feat: save and return events created by an admin" -m "GREEN: POST /api/events now validates the body, saves the event in MongoDB through an event service and returns it with its id. Rules such as a unique code, a positive price and no past dates are not enforced yet and will be driven by the next tests. Used an AI assistant to write the schemas, service and route." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The layers match registration: the router handles HTTP, the service saves, and one mapper (to_event_response) turns a stored document into the response. Future event routes, like list and update, will reuse that mapper."
"FastAPI validates the body against EventCreate before my code runs, so the date arrives as a real datetime, not as text."
"I kept the event rules out on purpose. This commit only proves the happy path, and the commit message lists what is still missing."
"One honest weakness: I store the price as a float to keep this step simple. For real money I would use an integer number of paise or MongoDB's Decimal128, because floats can have rounding errors."

Run pytest, and when you see 21 passed, say "next". The Refactor step is a quick look. After that comes the first event business rule from the assignment: the Red test that two events cannot share the same event code, which returns a clear error and keeps only one event in the database.

next

Step 21: REFACTOR, remove a repeated schema

I checked the code from this cycle and found one real piece of duplication. EventCreate and EventResponse list exactly the same seven fields, and EventResponse only adds id. If an event gets a new field later, you would have to remember to edit both.

In backend\app\schemas.py, replace only the EventResponse class:

python
class EventResponse(EventCreate):
    """An event as we send it back: everything an admin sent, plus its unique id."""

    id: str

EventResponse now inherits every field from EventCreate and adds id. The JSON field order changes slightly (id comes last), which doesn't matter for an API.

Don't touch the tests. Run:

powershell
pytest

You must still see 21 passed.

powershell
git add .
git commit -m "refactor: derive EventResponse from EventCreate" -m "REFACTOR: EventResponse repeated all seven fields of EventCreate, so it now inherits them and only adds the id. A new event field is now one edit. Behavior is unchanged and all tests still pass. Used an AI assistant to suggest the inheritance." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"A response is 'what was created, plus the id', so inheritance matches the real relationship. I did it right after the feature was green, with the tests as a safety net."
"I did not split schemas.py into user and event files yet. It's still short, and splitting now would be organizing for its own sake."
Step 22: RED, event codes must be unique

This is the first business rule from the assignment: no two events may share an event code, and a duplicate must be rejected with a clear error. It follows the same plan as the duplicate email, with the test first.

Add this test to the end of backend\tests\test_events_create.py:

python
def test_duplicate_event_code_is_rejected(client, db, admin_headers, event_payload):
    first = client.post("/api/events", json=event_payload, headers=admin_headers)
    second = client.post(
        "/api/events",
        json={**event_payload, "name": "A Different Show"},
        headers=admin_headers,
    )

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["detail"] == "Event code already exists"
    assert db.events.count_documents({"code": event_payload["code"]}) == 1

The second event has a different name, so the code is the only thing it shares with the first. That proves the rule is about the code and not about two identical events.

Run:

powershell
pytest

You should see 1 failed, 21 passed. The new test fails with assert 201 == 409, because the API currently saves both events. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for duplicate event codes" -m "RED: creating a second event with an event code that already exists should return 409 with the message 'Event code already exists' and keep only one event in the database. It fails because duplicates are currently accepted. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"This is the 'unique event code' business rule. The test checks the status (409 Conflict), the exact message (the assignment asks for a clear error), and that the database still holds only one event."
"The second event has a different name on purpose, so the test proves the rule is about the code and not about copying a whole event."
"I'll build this in two layers, like the email rule: a friendly check in the service first, then a unique index in MongoDB as the final guard against two requests at the same moment."
"The rule must also hold when an admin updates an event's code. That will get its own test when I build the update endpoint."

Run pytest, confirm 1 failed, 21 passed with 201 == 409, and say "next" for Step 22 GREEN.

next

Step 22: GREEN, reject a duplicate event code

This follows the plan from the email rule: a quick, friendly check in the service first. The unique index in MongoDB, as the final guard, gets its own test-driven cycle right after.

1. Add this to the end of backend\app\errors.py:

python
class EventCodeAlreadyExistsError(DomainError):
    """Raised when an event is saved with a code that another event already uses."""

    message = "Event code already exists"

2. Replace backend\app\error_handlers.py:

python
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.errors import (
    AdminRequiredError,
    DomainError,
    EmailAlreadyRegisteredError,
    EventCodeAlreadyExistsError,
    InvalidCredentialsError,
    NotAuthenticatedError,
)

# Which HTTP status each business error should produce.
STATUS_BY_ERROR: dict[type[DomainError], int] = {
    EmailAlreadyRegisteredError: status.HTTP_409_CONFLICT,
    EventCodeAlreadyExistsError: status.HTTP_409_CONFLICT,
    InvalidCredentialsError: status.HTTP_401_UNAUTHORIZED,
    NotAuthenticatedError: status.HTTP_401_UNAUTHORIZED,
    AdminRequiredError: status.HTTP_403_FORBIDDEN,
}


def register_error_handlers(application: FastAPI) -> None:
    """Turn business errors raised anywhere in the app into clean JSON responses."""

    @application.exception_handler(DomainError)
    async def handle_domain_error(request: Request, error: DomainError):
        code = STATUS_BY_ERROR.get(type(error), status.HTTP_400_BAD_REQUEST)
        return JSONResponse(status_code=code, content={"detail": error.message})

3. Replace backend\app\services\event_service.py:

python
from pymongo.database import Database

from app.errors import EventCodeAlreadyExistsError
from app.schemas import EventCreate, EventResponse


def create_event(db: Database, data: EventCreate) -> EventResponse:
    """Save a new event and return it with its generated id."""
    if db.events.find_one({"code": data.code}):
        raise EventCodeAlreadyExistsError()

    document = data.model_dump()
    db.events.insert_one(document)  # MongoDB adds the "_id" to this dict.
    return to_event_response(document)


def to_event_response(event: dict) -> EventResponse:
    """Turn a stored event document into the details we send out."""
    return EventResponse(
        id=str(event["_id"]),
        code=event["code"],
        name=event["name"],
        venue=event["venue"],
        category=event["category"],
        starts_at=event["starts_at"],
        ticket_price=event["ticket_price"],
        seats_available=event["seats_available"],
    )

Run:

powershell
pytest

You should see 22 passed.

Commit and push:

powershell
git add .
git commit -m "feat: reject events that reuse an existing event code" -m "GREEN: the event service checks whether an event with the same code exists and raises EventCodeAlreadyExistsError, which the central handler turns into a 409 'Event code already exists'. Two requests at the same moment can still slip through, so a unique index will follow. Used an AI assistant to write the check and error." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"I reused the pattern from the duplicate email: the service raises a plain business error, and the central handler picks 409. Adding the rule meant one error class, one line in the status table and one if in the service. No route changed."
"I know this check alone has a race condition: two admins creating the same code at the same moment could both pass it. The commit message says so, and the next cycle closes it with a unique index in MongoDB."
"I also know the rule needs to cover updates to an event's code. That has no test yet, so I will handle it when I build the update endpoint."

Run pytest, and when you see 22 passed, say "next". The Refactor step is a quick look at whether the service needs tidying. After that, the next Red test is the database-level one: ensure_indexes must also create a unique index on events.code, so MongoDB itself refuses a second event with the same code.

next

Step 22: REFACTOR, nothing needed

I checked the code from this cycle. create_event is a short check followed by a save, and to_event_response is a single mapper. It has the same shape as the registration service, and the new error took one class and one line in the status table. There is nothing to clean up, so there is no refactor commit. Make sure your Green commit is pushed.

Step 23: RED, the database must refuse duplicate event codes

Like the email rule, the service check can be beaten by two requests arriving at the same moment. The test talks to the database directly, skipping the API, and uses the same ensure_indexes function we already have.

Add this test to the end of backend\tests\test_database_indexes.py:

python
def test_database_rejects_two_events_with_the_same_code(db):
    ensure_indexes(db)

    db.events.insert_one({"code": "EVT001"})

    with pytest.raises(DuplicateKeyError):
        db.events.insert_one({"code": "EVT001"})

Run:

powershell
pytest

You should see 1 failed, 22 passed. The new test fails with:

Failed: DID NOT RAISE <class 'pymongo.errors.DuplicateKeyError'>

ensure_indexes runs fine, but it only creates the email index, so MongoDB happily accepts the second event. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for unique event code index" -m "RED: the database itself should refuse two events with the same code, even if two requests arrive at the same moment. It fails because ensure_indexes only creates the user email index. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"This is the second layer for the unique event code rule. The service check gives a friendly answer almost every time, but only the database can stop two simultaneous requests."
"The failure message, DID NOT RAISE, tells me exactly what is missing: the database accepted something it should have refused."
"The test only uses code, not a full event. It tests the database rule alone, so if it fails later I know the index is the problem and not the API."
"The app already calls ensure_indexes at startup, so once this test passes, the real database will get the new index the next time the server starts."

Run pytest, confirm 1 failed, 22 passed with DID NOT RAISE, and say "next". Step 23 GREEN is one line in ensure_indexes. After that comes the race-condition test for events, where the service must turn MongoDB's duplicate error into the same clean 409, as we did for emails.

next

Updating the index setup in the database module.
Step 23: GREEN, add the unique index on event code

In backend\app\database.py, replace only the ensure_indexes function:

python
def ensure_indexes(db: Database) -> None:
    """Create the rules the database must enforce itself. Safe to run many times."""
    db.users.create_index([("email", ASCENDING)], unique=True)
    db.events.create_index([("code", ASCENDING)], unique=True)

The only new line is the db.events.create_index(...) call.

Run:

powershell
pytest

You should see 23 passed.

One thing to watch outside the tests. ensure_indexes also runs when the real server starts. If your real database already has two events with the same code from manual testing, MongoDB refuses to build the index and the server fails at startup with a DuplicateKeyError. Tests use their own database, so pytest is not affected. If it happens, delete the duplicate events from your real database and start the server again.

Commit and push:

powershell
git add .
git commit -m "feat: add unique index on event code" -m "GREEN: ensure_indexes now also creates a unique index on events.code, so MongoDB itself refuses two events with the same code. The index is created on app startup. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"It's one line, because I built ensure_indexes for the email rule and made it safe to run repeatedly. Adding a rule means adding a line, and the startup hook picks it up automatically."
"Now the unique event code rule has two layers: the service gives a friendly 409 in nearly every case, and the index is the final guard against simultaneous requests."
"The index is only built if existing data already follows the rule. That is why I would clean up duplicates before deploying to a database that already has data."

Run pytest, and when you see 23 passed, say "next". The Refactor step is a quick look. After that comes the race-condition test for events: the database refuses the second insert, and the API must turn that error into the same clean 409 Event code already exists, instead of a 500.

next

Step 23: REFACTOR, nothing needed

I looked at ensure_indexes. It is now two lines, one per rule, each with an obvious meaning. A loop or config table for two items would be harder to read, so there is no refactor commit. Make sure your Green commit is pushed.

Step 24: RED, a duplicate event that slips past the check

This is the race condition test for events, like the one we wrote for emails. There is one difference you need to know about. In the email test we replaced find_one for every collection. Here that would break the admin login, because get_current_user also uses find_one on the users collection, and the request would fail with a 401 before reaching the event code. So our fake find_one pretends to find nothing only for events, and uses the real one for everything else.

Add these imports at the top of backend\tests\test_events_create.py:

python
from unittest.mock import patch

from fastapi.testclient import TestClient
from pymongo.collection import Collection

from app.database import ensure_indexes
from app.main import app

Then add this test to the end of the file:

python
def test_duplicate_event_code_slipping_past_the_check_returns_409(
    client, db, admin_headers, event_payload
):
    ensure_indexes(db)
    db.events.insert_one({"code": event_payload["code"]})
    # Return real HTTP responses instead of raising crashes inside the test.
    lenient_client = TestClient(app, raise_server_exceptions=False)

    real_find_one = Collection.find_one

    def find_one_blind_to_events(self, *args, **kwargs):
        """Simulate the race: the event code check finds nothing."""
        if self.name == "events":
            return None
        return real_find_one(self, *args, **kwargs)

    with patch.object(Collection, "find_one", find_one_blind_to_events):
        response = lenient_client.post(
            "/api/events", json=event_payload, headers=admin_headers
        )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"
    assert db.events.count_documents({"code": event_payload["code"]}) == 1

Run:

powershell
pytest

You should see 1 failed, 23 passed. The new test fails with assert 500 == 409. The unique index correctly blocks the duplicate, but the service doesn't catch MongoDB's DuplicateKeyError, so the user would get a generic server error. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for duplicate event code race condition" -m "RED: if two requests pass the event code check at the same moment, the unique index blocks the second insert, and the API should still answer 409 Event code already exists. It fails with a 500 because DuplicateKeyError is not handled. The race is simulated by making the existence check blind to the events collection only, so admin login still works. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The first race test faked find_one everywhere. It worked because that endpoint needed no login. This endpoint needs an admin, and the login also uses find_one, so a blanket fake would have failed for the wrong reason. I narrowed the fake to the events collection. A test should fail only for the reason its name gives."
"The database and the unique index are real. Only the 'does it exist?' check is faked, so the test still proves the database is the last line of defense."
"A 500 means 'our bug', but a duplicate code is the caller's mistake, so it must be a 409."

Run pytest, confirm 1 failed, 23 passed with 500 == 409, and say "next" for Step 24 GREEN.

next

Step 24: GREEN, turn the database's duplicate error into a 409

The fix is the same as for emails. Catch MongoDB's DuplicateKeyError in the service and raise our own business error.

Replace backend\app\services\event_service.py:

python
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.errors import EventCodeAlreadyExistsError
from app.schemas import EventCreate, EventResponse


def create_event(db: Database, data: EventCreate) -> EventResponse:
    """Save a new event and return it with its generated id."""
    if db.events.find_one({"code": data.code}):
        raise EventCodeAlreadyExistsError()

    document = data.model_dump()
    try:
        db.events.insert_one(document)  # MongoDB adds the "_id" to this dict.
    except DuplicateKeyError as error:
        # Another request saved the same code after our quick check.
        raise EventCodeAlreadyExistsError() from error
    return to_event_response(document)


def to_event_response(event: dict) -> EventResponse:
    """Turn a stored event document into the details we send out."""
    return EventResponse(
        id=str(event["_id"]),
        code=event["code"],
        name=event["name"],
        venue=event["venue"],
        category=event["category"],
        starts_at=event["starts_at"],
        ticket_price=event["ticket_price"],
        seats_available=event["seats_available"],
    )

The only new part is the try/except around insert_one.

Run:

powershell
pytest

You should see 24 passed.

Commit and push:

powershell
git add .
git commit -m "fix: return 409 when the database rejects a duplicate event code" -m "GREEN: the event service catches DuplicateKeyError from the unique index and raises EventCodeAlreadyExistsError, so a race between two requests gives the same clean 409 instead of a 500. Used an AI assistant to write the error handling." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The event code rule now has the same two layers as the email rule: a quick check for a friendly answer, and the unique index as the final guard. Both end in the same error, so the API gives the same 409 either way."
"I reused EventCodeAlreadyExistsError, so the central handler produced the 409 without any new code."
"I don't change the quick check. It is still useful, because it avoids a database write in the common case."

Run pytest, and when you see 24 passed, say "next". The Refactor step is a quick look, and this time there is something worth cleaning. The try/except DuplicateKeyError pattern now exists in two services, and so do the "check first, then insert" steps. After that, we move on to the next event rules: validation (a positive price, a non-negative seat count and a start date in the future).

next

Step 24: REFACTOR, one helper for "insert, but the database may say no"

Both _insert_user and create_event now have the same block: insert a document, catch MongoDB's DuplicateKeyError, raise a business error. We move that block into one helper.

I'm leaving the two "check first" lookups alone. They search different collections by different fields, so merging them would be forced.

1. Replace backend\app\database.py:

python
from pymongo import ASCENDING, MongoClient
from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.config import settings

client = MongoClient(settings.mongodb_url)


def get_db() -> Database:
    """Return the application database. Used as a FastAPI dependency."""
    return client[settings.database_name]


def ensure_indexes(db: Database) -> None:
    """Create the rules the database must enforce itself. Safe to run many times."""
    db.users.create_index([("email", ASCENDING)], unique=True)
    db.events.create_index([("code", ASCENDING)], unique=True)


def insert_unique(
    collection: Collection, document: dict, error_class: type[Exception]
) -> None:
    """Insert a document. If a unique index refuses it, raise the given error instead."""
    try:
        collection.insert_one(document)  # MongoDB adds the "_id" to this dict.
    except DuplicateKeyError as duplicate:
        raise error_class() from duplicate

2. Replace backend\app\services\user_service.py:

python
from pymongo.database import Database

from app.database import insert_unique
from app.errors import EmailAlreadyRegisteredError, InvalidCredentialsError
from app.schemas import LoginRequest, TokenResponse, UserCreate, UserResponse
from app.security import create_access_token, hash_password, verify_password


def register_user(db: Database, data: UserCreate) -> UserResponse:
    """Create a new user account and return their public details."""
    if _find_user_by_email(db, data.email):
        raise EmailAlreadyRegisteredError()

    return to_user_response(_insert_user(db, data))


def login_user(db: Database, data: LoginRequest) -> TokenResponse:
    """Log a user in and return an access token."""
    user = _find_user_by_email(db, data.email)
    if user is None or not verify_password(data.password, user["password_hash"]):
        raise InvalidCredentialsError()
    return TokenResponse(access_token=create_access_token(str(user["_id"])))


def to_user_response(user: dict) -> UserResponse:
    """Turn a stored user document into the public details we may send out."""
    return UserResponse(
        id=str(user["_id"]),
        name=user["name"],
        email=user["email"],
        role=user["role"],
    )


def _find_user_by_email(db: Database, email: str) -> dict | None:
    """Return the stored user with this email, or None if there is no such user."""
    return db.users.find_one({"email": email})


def _insert_user(db: Database, data: UserCreate) -> dict:
    """Save the user with a hashed password and return the saved document."""
    document = {
        "name": data.name,
        "email": data.email,
        "password_hash": hash_password(data.password),
        "role": "user",
    }
    # If another request saved the same email after our quick check, the
    # unique index refuses the insert and we raise a clean business error.
    insert_unique(db.users, document, EmailAlreadyRegisteredError)
    return document

3. Replace backend\app\services\event_service.py:

python
from pymongo.database import Database

from app.database import insert_unique
from app.errors import EventCodeAlreadyExistsError
from app.schemas import EventCreate, EventResponse


def create_event(db: Database, data: EventCreate) -> EventResponse:
    """Save a new event and return it with its generated id."""
    if db.events.find_one({"code": data.code}):
        raise EventCodeAlreadyExistsError()

    document = data.model_dump()
    insert_unique(db.events, document, EventCodeAlreadyExistsError)
    return to_event_response(document)


def to_event_response(event: dict) -> EventResponse:
    """Turn a stored event document into the details we send out."""
    return EventResponse(
        id=str(event["_id"]),
        code=event["code"],
        name=event["name"],
        venue=event["venue"],
        category=event["category"],
        starts_at=event["starts_at"],
        ticket_price=event["ticket_price"],
        seats_available=event["seats_available"],
    )

Don't touch the tests. Run:

powershell
pytest

You must still see 24 passed. The two race-condition tests now cover the helper from both sides.

powershell
git add .
git commit -m "refactor: share one helper for inserts guarded by a unique index" -m "REFACTOR: users and events both caught DuplicateKeyError and raised a business error, so that block is now insert_unique in database.py. Behavior is unchanged and all tests still pass, including both race condition tests. Used an AI assistant to suggest the helper." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"I waited until the same block appeared twice, and I made the helper take the error class, so each caller keeps its own message and status code."
"I didn't merge the two 'check first' lookups, since they differ. Duplication is only worth removing when the pieces truly mean the same thing."
"Both race condition tests passed without edits. They test behavior, so they didn't care that the code moved."
Step 25: RED, a negative ticket price is rejected

Now event validation. The assignment doesn't give price rules, so this is a design decision. A negative price makes no sense, but I'll allow 0, because free events exist. Tell me if you'd rather require a price above 0.

Add this test to the end of backend\tests\test_events_create.py:

python
def test_event_with_a_negative_price_is_rejected(
    client, db, admin_headers, event_payload
):
    event_payload["ticket_price"] = -5

    response = client.post("/api/events", json=event_payload, headers=admin_headers)

    assert response.status_code == 422
    assert db.events.count_documents({}) == 0

Run:

powershell
pytest

You should see 1 failed, 24 passed. The new test fails with assert 201 == 422, because the API currently saves an event with a price of -5. That is the correct red.

powershell
git add .
git commit -m "test: add failing test for a negative event price" -m "RED: creating an event with a negative ticket price should return 422 and save nothing. It fails because any price is currently accepted. A price of 0 stays allowed for free events. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The assignment doesn't specify price rules, so I made a product decision: negative prices are invalid and zero is allowed. I wrote the decision down in the commit message so the interview can discuss it."
"I use the shared event_payload fixture and change one field. That way the 422 can only be about the price."
"I check that nothing was saved, because a rejected request must not leave data behind."

Run pytest, confirm 1 failed, 24 passed with 201 == 422, and say "next" for Step 25 GREEN. It's a one-line schema change.

next

Adding a non-negative price constraint to event schema.
Step 25: GREEN, reject negative prices

It's a one-line schema change. In backend\app\schemas.py, replace only the EventCreate class:

python
class EventCreate(BaseModel):
    """Data an admin sends to create an event."""

    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price: float = Field(ge=0)
    seats_available: int

Field(ge=0) means "greater than or equal to 0". Field is already imported at the top of the file. EventResponse inherits from EventCreate, so the rule applies there too. That is fine, because stored prices already follow it.

Run:

powershell
pytest

You should see 25 passed.

Commit and push:

powershell
git add .
git commit -m "feat: reject events with a negative ticket price" -m "GREEN: ticket_price in EventCreate now has ge=0, so a negative price gets a 422 response and nothing is saved. A price of 0 is still allowed for free events. Used an AI assistant to suggest the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Like the email and password rules, this lives in the schema. FastAPI rejects the request before my route or service runs, so the rule can't be forgotten in one code path."
"ge=0 is 'greater than or equal to zero'. I chose ge and not gt on purpose, because free events are a real use case. The decision is visible in one place, so it is easy to change."
"I told you about my float concern earlier: floats can have rounding errors with money. For a larger system I would store the price in the smallest currency unit as an integer. For this kata I kept it simple and I can explain the trade-off."

Run pytest, and when you see 25 passed, say "next". The Refactor step is a quick look, and I expect nothing to change. After that, the next Red tests are the other two event rules: seats available must be a whole number that is not negative, and a new event's start date must be in the future.

PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend> pytest    
==================== test session starts ====================
platform win32 -- Python 3.13.3, pytest-8.3.5, pluggy-1.5.0   
rootdir: C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.9.0, cov-7.1.0
collected 25 items                                           

tests\test_auth_login.py ...                           [ 12%]
tests\test_auth_me.py ......                           [ 36%]
tests\test_auth_register.py .......                    [ 64%]
tests\test_database_indexes.py ..                      [ 72%]
tests\test_events_create.py .....F                     [ 96%]
tests\test_health.py .                                 [100%] 

========================= FAILURES ========================== 
_______ test_event_with_a_negative_price_is_rejected ________ 

client = <starlette.testclient.TestClient object at 0x000002087AAB3A10>
db = Database(MongoClient(host=['localhost:27017'], document_class=dict, tz_aware=False, connect=True), 'event_booking_test')
admin_headers = {'Authorization': 'Bearer [REDACTED-JWT]'}
event_payload = {'category': 'concert', 'code': 'EVT001', 'name': 'Rock Night', 'seats_available': 100, ...}

    def test_event_with_a_negative_price_is_rejected(
        client, db, admin_headers, event_payload
    ):
        event_payload["ticket_price"] = -5

        response = client.post("/api/events", json=event_payload, headers=admin_headers)

      assert response.status_code == 422

E       assert 201 == 422
E        +  where 201 = <Response [201 Created]>.status_code  

tests\test_events_create.py:86: AssertionError
================== short test summary info ================== 
FAILED tests/test_events_create.py::test_event_with_a_negative_price_is_rejected - assert 201 == 422
=============== 1 failed, 24 passed in 11.37s =============== 
PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend>

This output is the expected red for Step 25: 1 failed, 24 passed with assert 201 == 422. It means the negative price is still accepted, so the Green change isn't in your code yet. Either you ran pytest before applying it, or the edit didn't reach the file pytest is using.

Apply the Green change

In backend\app\schemas.py, replace the EventCreate class with this one:

python
class EventCreate(BaseModel):
    """Data an admin sends to create an event."""

    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price: float = Field(ge=0)
    seats_available: int

The only change is ticket_price: float = Field(ge=0). Field is already imported at the top of the file, from the line from pydantic import BaseModel, EmailStr, Field.

Check the edit really landed

Save the file, then run this from the backend folder:

powershell
Select-String -Path app\schemas.py -Pattern "ge=0"

It should print one line containing ticket_price: float = Field(ge=0). If it prints nothing, the change isn't in the file your terminal is using. Earlier in this project we had two copies of the folder (one under Downloads and one directly under your user folder), so make sure you edit the one in your terminal's path, C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend.

Then run:

powershell
pytest

You should see 25 passed.

Commit and push

Your red commit should already be pushed. Now commit the green:

powershell
git add .
git commit -m "feat: reject events with a negative ticket price" -m "GREEN: ticket_price in EventCreate now has ge=0, so a negative price gets a 422 response and nothing is saved. A price of 0 is still allowed for free events. Used an AI assistant to suggest the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Seeing the test fail first, with 201 == 422, proved the test really checks the rule. Then a one-line change turned it green. That is the whole Red-Green idea, and the output you pasted is the red half."
"The rule lives in the schema, so FastAPI rejects the request before my route or service runs."

Run pytest, and when you see 25 passed, say "next". The Refactor step is a quick look, and then the next Red test is the seats rule: seats available must not be negative.

next

Step 25: REFACTOR, nothing needed

The change from this cycle was one line in the schema (Field(ge=0)), and the new test is short and uses the shared event_payload fixture. There is nothing to clean up, so there is no refactor commit. Make sure your Green commit is pushed.

When the seats rule is green, the price test and the seats test will have the same shape, and we'll merge them into one parametrized test, as we did for registration.

Step 26: RED, negative seats are rejected

Seats available can't be below zero. I'll allow 0, because an event can be sold out, and an admin may create an event with no seats and add them later with the add-seats endpoint. Tell me if you'd rather require at least 1.

Add this test to the end of backend\tests\test_events_create.py:

python
def test_event_with_negative_seats_is_rejected(
    client, db, admin_headers, event_payload
):
    event_payload["seats_available"] = -1

    response = client.post("/api/events", json=event_payload, headers=admin_headers)

    assert response.status_code == 422
    assert db.events.count_documents({}) == 0

Run:

powershell
pytest

You should see 1 failed, 25 passed. The new test fails with assert 201 == 422, because the API currently saves an event with -1 seats. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for negative seats on a new event" -m "RED: creating an event with a negative number of seats should return 422 and save nothing. It fails because any whole number is currently accepted. Zero seats stays allowed, since an event can start sold out and get seats later. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The assignment says seats available must never go wrong, and the booking rules depend on this number. So I protect it at the entry point: an event can't start with negative seats."
"The field is already an int, so FastAPI rejects text like abc and decimals like 10.5 on its own. This test covers the case the type alone can't: a whole number that makes no sense."
"Zero is allowed on purpose. It is my product decision, and it is written in the commit message so I can defend it."

Run pytest, confirm 1 failed, 25 passed with 201 == 422, and say "next" for Step 26 GREEN. It is the same one-line schema change as the price.

next

Step 26: GREEN, reject negative seats

It's the same one-line change as the price. In backend\app\schemas.py, replace only the EventCreate class:

python
class EventCreate(BaseModel):
    """Data an admin sends to create an event."""

    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price: float = Field(ge=0)
    seats_available: int = Field(ge=0)

The only new part is Field(ge=0) on seats_available. EventResponse inherits from EventCreate, so the rule applies there too, which is fine because stored events already follow it.

Save the file, then run:

powershell
pytest

You should see 26 passed. If you still see 201 == 422, run this to check the edit landed in the file your terminal is using:

powershell
Select-String -Path app\schemas.py -Pattern "ge=0"

It should print two lines, one for the price and one for the seats.

Commit and push:

powershell
git add .
git commit -m "feat: reject events with negative seats" -m "GREEN: seats_available in EventCreate now has ge=0, so a negative number of seats gets a 422 response and nothing is saved. Zero seats is still allowed. Used an AI assistant to suggest the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Same pattern as the price: the rule lives in the schema, so FastAPI rejects the request before my route or service runs."
"I protect the seat count at the entry point, because the booking rules (seats must not go negative, tickets can't exceed seats) all depend on this number being sane."
"ge=0 allows zero on purpose, so an admin can create an event first and add seats later with the add-seats endpoint."

Run pytest, and when you see 26 passed, say "next". The Refactor step has a real job this time: the negative price test and the negative seats test have the same shape, so we'll merge them into one parametrized test, as we did for registration.

next

Step 26: REFACTOR, merge the two number tests

The negative price test and the negative seats test have the same shape: change one field to a bad value, expect 422, expect nothing saved. We merge them into one parametrized test, as we did for registration. No production code changes.

In backend\tests\test_events_create.py:

Add import pytest at the top, with the other imports.
Delete test_event_with_a_negative_price_is_rejected and test_event_with_negative_seats_is_rejected.
Add this at the end of the file:
python
@pytest.mark.parametrize(
    "field, bad_value",
    [
        ("ticket_price", -5),
        ("seats_available", -1),
    ],
)
def test_event_with_invalid_numbers_is_rejected(
    client, db, admin_headers, event_payload, field, bad_value
):
    event_payload[field] = bad_value

    response = client.post("/api/events", json=event_payload, headers=admin_headers)

    assert response.status_code == 422
    assert db.events.count_documents({}) == 0

Run:

powershell
pytest

You must still see 26 passed, because the one parametrized test counts as two.

powershell
git add .
git commit -m "refactor: merge event number validation tests into one parametrized test" -m "REFACTOR: the negative price and negative seats tests had the same structure, so they now share one parametrized test. Same cases, same assertions, no production code changed. Used an AI assistant to suggest the parametrization." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview: "When two tests differ only in their input, I parametrize them. Each case still reports on its own, and a new numeric rule is one extra line in the list."

A correction to my earlier plan

I said the next rule would be "a new event's start date must be in the future". I checked the assignment again, and it doesn't say that. Its rule is "an event whose date and time have already passed cannot be booked". Creating a past event isn't forbidden. If we blocked it, we would add a rule nobody asked for, and automated checks that create a past event to test the booking rule would fail. So we skip that rule and enforce the real one when we build booking.

Step 27: RED, list upcoming events

Next is GET /api/events: "view a list of all upcoming events". It is a protected route, so the test uses a logged-in normal user. To keep the test about listing only, it puts the event straight into the test database.

Create backend\tests\test_events_list.py:

python
from datetime import datetime, timedelta, timezone


def make_event(code: str, starts_in: timedelta) -> dict:
    """A stored event document that starts the given time from now."""
    return {
        "code": code,
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "starts_at": datetime.now(timezone.utc) + starts_in,
        "ticket_price": 499.0,
        "seats_available": 100,
    }


def test_logged_in_user_sees_an_upcoming_event(client, db, user_headers):
    db.events.insert_one(make_event("EVT001", timedelta(days=30)))

    response = client.get("/api/events", headers=user_headers)

    assert response.status_code == 200
    events = response.json()
    assert len(events) == 1
    assert events[0]["code"] == "EVT001"

Run:

powershell
pytest

You should see 1 failed, 26 passed. The new test fails with assert 405 == 200. The path /api/events exists for POST, but not for GET, so FastAPI answers "405 Method Not Allowed". That is the correct red.

powershell
git add .
git commit -m "test: add failing test for listing upcoming events" -m "RED: a logged-in user calling GET /api/events should get 200 with the upcoming event. It fails with 405 because the path only supports POST so far. Events are inserted straight into the test database to keep the test about listing only. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"I put the event straight into the database so this test only fails when listing breaks, not when creating breaks. Creating already has its own tests."
"405 and 404 look similar but differ: 404 means the path doesn't exist, and 405 means the path exists but not for this HTTP method. It's a useful clue about where we are."
"I start with one upcoming event. Excluding past events and sorting by date will each get their own failing test."

Run pytest, confirm 1 failed, 26 passed with 405 == 200, and say "next" for Step 27 GREEN.

next

Step 27: GREEN, list events for a logged-in user

We write only what the test needs: a service function that reads events, and a GET /api/events route that requires a login. Filtering out past events and sorting by date come from later tests.

1. Add this function to backend\app\services\event_service.py, right after create_event:

python
def list_events(db: Database) -> list[EventResponse]:
    """Return every stored event."""
    return [to_event_response(event) for event in db.events.find()]

2. Replace backend\app\routers\events.py:

python
from fastapi import APIRouter, Depends, status
from pymongo.database import Database

from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.schemas import EventCreate, EventResponse
from app.services import event_service

router = APIRouter(prefix="/api", tags=["events"])


@router.post(
    "/events",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_event(event: EventCreate, db: Database = Depends(get_db)):
    """Create an event. Admin only."""
    return event_service.create_event(db, event)


@router.get(
    "/events",
    response_model=list[EventResponse],
    dependencies=[Depends(get_current_user)],
)
def list_events(db: Database = Depends(get_db)):
    """List events. Any logged-in user may call this."""
    return event_service.list_events(db)

Run:

powershell
pytest

You should see 27 passed.

Commit and push:

powershell
git add .
git commit -m "feat: add GET /api/events for logged-in users" -m "GREEN: logged-in users can list events. The route reuses get_current_user, so a missing token gives 401. It returns every stored event for now, because excluding past events and sorting will be driven by the next tests. Used an AI assistant to write the service function and route." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The list route uses the same get_current_user guard as /me, so the assignment's 'protected' rule is covered by code that already has tests. I'll still add a small test that a request without a token gets 401, so the rule is pinned for this route."
"The commit message says plainly that past events are still included. The assignment says 'upcoming events', so the next failing test drives the filter."
"response_model=list[EventResponse] means every event goes through the same mapper and schema as create, so the shape is consistent."

A problem I want to flag before it bites us. The MongoDB client returns dates without a timezone (a "naive" datetime). Two things follow:

The JSON date has no Z or offset. Browsers read such a date as local time, so the frontend could show events at the wrong hour.
Comparing it with datetime.now(timezone.utc) in the next step raises a TypeError, because Python won't compare naive and timezone-aware datetimes.

The fix is a single option on the client: MongoClient(settings.mongodb_url, tz_aware=True). We'll let a failing test drive it in the next cycle, since the upcoming-only filter will force it.

Run pytest, and when you see 27 passed, say "next". The Refactor step is a quick look. After that, the Red test is that a past event is not in the list, and it will fail the way I described.

next

Step 27: REFACTOR, nothing needed in the code

The production code from this cycle is two short additions: a one-line service function and a thin route. There is nothing to clean, so no refactor commit. Make sure your Green commit is pushed.

I promised a test that the list route requires a login. Like the expired-token tests, it will pass right away, because the route already uses get_current_user. It is a characterization test: it pins the rule so nobody can remove the guard by accident.

Add this to the end of backend\tests\test_events_list.py:

python
def test_listing_events_requires_a_login(client):
    response = client.get("/api/events")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"

Run pytest. You should see 28 passed.

Prove it can fail. In backend\app\routers\events.py, temporarily delete the line dependencies=[Depends(get_current_user)], from the GET route only. Run pytest. The new test must fail with assert 200 == 401. Then undo it:

powershell
git restore app\routers\events.py
pytest

You must be back to 28 passed.

powershell
git add .
git commit -m "test: lock in that listing events requires a login" -m "Characterization test: it passes immediately because the list route already depends on get_current_user. Verified it can fail by temporarily removing the dependency, then reverting. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push
Step 28: RED, past events are not listed

The assignment says "view a list of all upcoming events", but our list returns everything. The test stores one event that started yesterday and one that starts in 30 days, and expects only the second one.

Add this to the end of backend\tests\test_events_list.py:

python
def test_past_events_are_not_listed(client, db, user_headers):
    db.events.insert_one(make_event("PAST01", timedelta(days=-1)))
    db.events.insert_one(make_event("NEXT01", timedelta(days=30)))

    response = client.get("/api/events", headers=user_headers)

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["NEXT01"]

Run:

powershell
pytest

You should see 1 failed, 28 passed. The failure is an assert that shows both codes, ['PAST01', 'NEXT01'] == ['NEXT01']. That is the correct red.

powershell
git add .
git commit -m "test: add failing test that past events are not listed" -m "RED: GET /api/events should only return events that have not started yet. It fails because both the past and the upcoming event are returned. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

A correction to what I said last time. I said this test would force the timezone fix. That is only true if we compare dates in Python. We'll filter inside the MongoDB query, which avoids the naive-versus-aware crash and is faster anyway, so Green won't need the fix. The timezone problem is still real, though. The list endpoint will send dates without a timezone, and browsers can show them at the wrong hour. It gets its own failing test after this cycle.

How to explain it in the interview:

"The test has two events, one past and one future. A test with only a past event could pass by accident if the API returned nothing at all."
"The list uses the assignment's own word, 'upcoming', so this rule comes straight from the requirements."
"I check the codes with an exact list, so the test would also catch wrong extra events."

Run pytest, confirm 1 failed, 28 passed, and say "next" for Step 28 GREEN.

next

Step 28: GREEN, list only upcoming events

As planned, the filter goes into the MongoDB query, so the database does the work and we never compare dates in Python.

In backend\app\services\event_service.py, add this import at the top:

python
from datetime import datetime, timezone

Then replace only the list_events function:

python
def list_events(db: Database) -> list[EventResponse]:
    """Return the events that have not started yet."""
    upcoming = {"starts_at": {"$gt": datetime.now(timezone.utc)}}
    return [to_event_response(event) for event in db.events.find(upcoming)]

$gt means "greater than", so only events that start after the current moment are returned. PyMongo converts the timezone-aware "now" to UTC before it sends the query, so the old naive-versus-aware crash can't happen here.

Run:

powershell
pytest

You should see 29 passed.

Commit and push:

powershell
git add .
git commit -m "feat: list only upcoming events" -m "GREEN: GET /api/events now asks MongoDB for events whose start time is after the current moment, so past events are excluded. Sorting by date will be driven by a later test. Used an AI assistant to write the query." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The filter is part of the database query, not a Python loop afterwards. The database can skip old events itself, which matters when there are thousands of events."
"This follows the assignment's wording: the list shows upcoming events. An event that has already started is not listed."
"I compare against datetime.now(timezone.utc), so the server's own timezone can't change the result. Dates are handled in UTC everywhere."
"The commit message says what is still missing, sorting, so the history shows an honest, small step."

Run pytest, and when you see 29 passed, say "next". The Refactor step is a quick look. After that, the Red test is the date format problem I flagged earlier: the list endpoint sends dates without a timezone, so the browser may show them at the wrong hour. It will fail with a clear assertion, and the fix is one option on the MongoDB client.

next

Step 28: REFACTOR, nothing needed

list_events is now three lines: build the filter, query, map. The filter has a clear name (upcoming), and the mapper is shared with create. There is nothing to clean, so there is no refactor commit. Make sure your Green commit is pushed.

Step 29: RED, event dates must carry a timezone

Here is the problem in plain words. MongoDB stores every date in UTC, but PyMongo hands it back without a timezone label by default. The API then sends 2027-01-11T10:00:00, with no Z and no offset. A browser reads a date like that as the viewer's local time, so an event could appear hours off. The test stores an event with a known moment and checks that the API sends a date that says which timezone it is in.

Add this to the end of backend\tests\test_events_list.py:

python
def test_listed_event_dates_carry_a_timezone(client, db, user_headers):
    event = make_event("EVT001", timedelta(days=30))
    db.events.insert_one(event)

    response = client.get("/api/events", headers=user_headers)

    shown = datetime.fromisoformat(response.json()[0]["starts_at"])
    assert shown.tzinfo is not None
    assert abs(shown - event["starts_at"]) < timedelta(seconds=1)

The second assert allows a one-second difference, because MongoDB keeps dates to the millisecond and drops the rest.

Run:

powershell
pytest

You should see 1 failed, 29 passed. The new test fails on the tzinfo line with something like assert None is not None, which says the date has no timezone. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test that listed event dates carry a timezone" -m "RED: the starts_at value returned by GET /api/events should say which timezone it is in, so browsers show the right time. It fails because MongoDB returns dates without a timezone by default. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

One thing to know before Green. Your tests build their own MongoDB connection in conftest.py, separate from the one in database.py. A fix only in database.py would not change what the tests see. So the Green step will move the client creation into one shared function that both files use. That keeps tests and the real app on the same setup, which is the point of testing.

How to explain it in the interview:

"A date without a timezone is ambiguous. 10:00:00 could be India, London or UTC. The API should always say which one, so every client shows the same moment."
"The test compares the moment itself, not the text, so formatting differences like Z versus +00:00 can't break it."
"I found this bug by thinking about the frontend. A backend test that only checks the server's own view would never see it, so I wrote the test from the client's point of view."

Run pytest, confirm 1 failed, 29 passed with the tzinfo assertion, and say "next" for Step 29 GREEN.

next

Step 29: GREEN, return dates with a timezone

The fix is one option on the MongoDB client: tz_aware=True. As I said last time, the tests build their own client in conftest.py, so we first create the client in one shared function that both files use. Then the tests and the real app can't drift apart.

1. Replace backend\app\database.py:

python
from pymongo import ASCENDING, MongoClient
from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.config import settings


def create_mongo_client() -> MongoClient:
    """Build the MongoDB client. tz_aware makes dates come back labelled as UTC."""
    return MongoClient(settings.mongodb_url, tz_aware=True)


client = create_mongo_client()


def get_db() -> Database:
    """Return the application database. Used as a FastAPI dependency."""
    return client[settings.database_name]


def ensure_indexes(db: Database) -> None:
    """Create the rules the database must enforce itself. Safe to run many times."""
    db.users.create_index([("email", ASCENDING)], unique=True)
    db.events.create_index([("code", ASCENDING)], unique=True)


def insert_unique(
    collection: Collection, document: dict, error_class: type[Exception]
) -> None:
    """Insert a document. If a unique index refuses it, raise the given error instead."""
    try:
        collection.insert_one(document)  # MongoDB adds the "_id" to this dict.
    except DuplicateKeyError as duplicate:
        raise error_class() from duplicate

2. Replace backend\tests\conftest.py (the whole file, so no edit is missed):

python
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.database import create_mongo_client, get_db
from app.main import app


@pytest.fixture
def db():
    """Give each test a clean, separate test database."""
    # Safety check: never wipe the real application database.
    assert settings.test_database_name != settings.database_name

    mongo_client = create_mongo_client()
    mongo_client.drop_database(settings.test_database_name)
    yield mongo_client[settings.test_database_name]
    mongo_client.drop_database(settings.test_database_name)
    mongo_client.close()


@pytest.fixture
def client(db):
    """A test client whose app uses the test database instead of the real one."""
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def credentials():
    """Email and password of a user that registers in the tests."""
    return {"email": "asha@example.com", "password": "Secret123"}


@pytest.fixture
def registered_user(client, credentials):
    """Create a user through the real API so login has someone to find."""
    response = client.post(
        "/api/auth/register", json={"name": "Asha", **credentials}
    )
    assert response.status_code == 201


@pytest.fixture
def user_headers(client, registered_user, credentials):
    """Authorization header for a logged-in normal user."""
    token = client.post("/api/auth/login", json=credentials).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def event_payload():
    """A valid request body for creating an event, 30 days from now."""
    return {
        "code": "EVT001",
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "starts_at": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
        "ticket_price": 499.0,
        "seats_available": 100,
    }


@pytest.fixture
def admin_headers(client, db):
    """Authorization header for a logged-in admin."""
    admin = {"email": "admin@example.com", "password": "AdminPass123"}
    client.post("/api/auth/register", json={"name": "Admin", **admin})
    db.users.update_one({"email": admin["email"]}, {"$set": {"role": "admin"}})
    token = client.post("/api/auth/login", json=admin).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

The old from pymongo import MongoClient import is gone from conftest.py, since the fixture now uses the shared function.

Run:

powershell
pytest

You should see 30 passed.

Commit and push:

powershell
git add .
git commit -m "fix: return event dates with a UTC timezone" -m "GREEN: the MongoDB client is now created in one shared function with tz_aware=True, used by both the app and the test fixtures, so stored dates come back labelled as UTC and browsers show the right time. Used an AI assistant to suggest the shared client function." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"MongoDB always stores dates in UTC. tz_aware=True just tells the driver to keep that label when it hands dates back, so the API sends +00:00 and every client agrees on the moment."
"I created the client in one function used by both the app and the tests. If the tests had their own copy, they could have passed while the real app stayed wrong."
"It's a one-line fix, but I only found the bug because I wrote a test from the frontend's point of view."

Run pytest, and when you see 30 passed, say "next". The Refactor step is a quick look. After that, the next Red test is sorting: upcoming events should come back with the soonest first, which is what a user expects on a homepage.

next

Step 29: REFACTOR, nothing needed

I checked the code from this cycle. The client now comes from one small function, used by both the app and the test fixtures, which is the clean shape we wanted. conftest.py is a list of short, single-purpose fixtures. There is nothing to tidy, so there is no refactor commit. Make sure your Green commit is pushed.

Step 30: RED, upcoming events come back soonest first

A homepage should show the event that happens next at the top. Right now the list comes back in whatever order MongoDB stores the events, which is usually the order they were created. The test inserts three events in a deliberately mixed-up order, so a correct sort is the only way to pass.

Add this to the end of backend\tests\test_events_list.py:

python
def test_upcoming_events_are_listed_soonest_first(client, db, user_headers):
    db.events.insert_one(make_event("LATER1", timedelta(days=60)))
    db.events.insert_one(make_event("SOON01", timedelta(days=10)))
    db.events.insert_one(make_event("MID001", timedelta(days=30)))

    response = client.get("/api/events", headers=user_headers)

    assert response.status_code == 200
    codes = [event["code"] for event in response.json()]
    assert codes == ["SOON01", "MID001", "LATER1"]

Run:

powershell
pytest

You should see 1 failed, 30 passed. The failure is an assert that shows the wrong order:

assert ['LATER1', 'SOON01', 'MID001'] == ['SOON01', 'MID001', 'LATER1']

That is the correct red. The events come back in the order they were saved.

Commit and push:

powershell
git add .
git commit -m "test: add failing test that upcoming events are listed soonest first" -m "RED: GET /api/events should return events ordered by start time, soonest first. It fails because events come back in the order they were stored. The test inserts three events in a mixed-up order so only a real sort can pass. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The assignment doesn't specify an order, so this is a product decision: a list of upcoming events is most useful with the next one first. I wrote the decision down in the commit message."
"I saved the events out of order on purpose. If I had saved them in the correct order, the test could pass by accident, since MongoDB tends to return documents in the order it stored them."
"The expected result is an exact list of codes, so the test fails on any wrong order, a missing event or an extra one."

Run pytest, confirm 1 failed, 30 passed with the wrong-order assertion, and say "next" for Step 30 GREEN. It's a one-line change in the query.

next

Step 30: GREEN, sort by start time

It's a one-line change. In backend\app\services\event_service.py, add ASCENDING to the imports at the top:

python
from pymongo import ASCENDING

Then replace only the list_events function:

python
def list_events(db: Database) -> list[EventResponse]:
    """Return the events that have not started yet, soonest first."""
    upcoming = {"starts_at": {"$gt": datetime.now(timezone.utc)}}
    cursor = db.events.find(upcoming).sort("starts_at", ASCENDING)
    return [to_event_response(event) for event in cursor]

The new part is .sort("starts_at", ASCENDING). Ascending order puts the earliest start time first.

Run:

powershell
pytest

You should see 31 passed.

Commit and push:

powershell
git add .
git commit -m "feat: list upcoming events soonest first" -m "GREEN: GET /api/events now sorts events by start time in ascending order, so the next event is at the top. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The database sorts, not Python. MongoDB can use an index for sorting, which matters once there are many events."
"It's the same query as before with one extra call, so the filter for upcoming events and the sort are both visible in the same place."
"I'm aware that sorting a large collection without an index on starts_at gets slow. I'd add an index on that field before going to production. For this kata the data is small, so I left it out, and I can explain the trade-off."

Run pytest, and when you see 31 passed, say "next". The Refactor step is a quick look. After that, the next feature is search: GET /api/events/search. The first Red test will search by a part of the event name, case-insensitive.

next

Step 30: REFACTOR, nothing needed

list_events is a filter, a sort and a mapper, in four short lines, and it reads top to bottom. There is no refactor commit for the code. Make sure your Green commit is pushed.

Step 31: search by name

Search is GET /api/events/search. Every search test needs events with different names, venues, categories, dates and prices. Right now make_event is stuck inside test_events_list.py. Before the Red test, we move it to a shared file and let it accept overrides. This is a pure refactor with all tests green.

1. Create backend\tests\helpers.py:

python
from datetime import datetime, timedelta, timezone


def make_event(code: str, starts_in: timedelta, **overrides) -> dict:
    """A stored event document that starts the given time from now.

    Pass keyword arguments such as name="Jazz Night" to change any field.
    """
    event = {
        "code": code,
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "starts_at": datetime.now(timezone.utc) + starts_in,
        "ticket_price": 499.0,
        "seats_available": 100,
    }
    return {**event, **overrides}

2. In backend\tests\test_events_list.py, delete the whole make_event function, and replace the import lines at the top with:

python
from datetime import datetime, timedelta

from tests.helpers import make_event

Run pytest. You must see 31 passed.

powershell
git add .
git commit -m "refactor: share the make_event test helper" -m "REFACTOR: moved make_event into tests/helpers.py and let it accept field overrides, because the search tests need events with different names, venues, categories, dates and prices. No test logic changed and all tests still pass. Used an AI assistant to suggest the helper." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push
Step 31: RED, search by part of the name

The assignment says search by name, venue, category, date range or price range. We build them one at a time, starting with name. A good name search should match part of a name and ignore capital letters, so rock finds Rock Night.

Create backend\tests\test_events_search.py:

python
from datetime import timedelta

from tests.helpers import make_event


def test_search_by_name_matches_part_of_the_name_ignoring_case(
    client, db, user_headers
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), name="Rock Night"))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), name="Jazz Evening"))

    response = client.get(
        "/api/events/search", params={"name": "rock"}, headers=user_headers
    )

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["EVT001"]

Run:

powershell
pytest

You should see 1 failed, 31 passed. The new test fails with assert 404 == 200, because the search route doesn't exist yet. That is the correct red.

powershell
git add .
git commit -m "test: add failing test for searching events by name" -m "RED: GET /api/events/search?name=rock should return only the events whose name contains the text, ignoring capital letters. It fails with 404 because the search route does not exist yet. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"I search by one field first. Venue, category, date range and price range each get their own failing test, so I always know which rule broke."
"The test has two events and expects exactly one back. A test with a single event could pass if the search ignored the text and returned everything."
"Partial, case-insensitive matching is a product decision, because nobody types the exact full name. It goes in the commit message so I can defend it."
"The search route needs a login, like the list. I'll add a small characterization test for that, as I did for the list."

One thing for later: when I add GET /api/events/{id}, FastAPI will try routes in the order they are written, so /events/search must be declared before /events/{id}, or "search" would be read as an id. I'll handle it when we get there.

Run pytest, confirm 1 failed, 31 passed with 404 == 200, and say "next" for Step 31 GREEN.

PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend> pytest
==================== test session starts ====================
platform win32 -- Python 3.13.3, pytest-8.3.5, pluggy-1.5.0   
rootdir: C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.9.0, cov-7.1.0
collected 31 items                                           

tests\test_auth_login.py ...                           [  9%]
tests\test_auth_me.py ......                           [ 29%]
tests\test_auth_register.py .......                    [ 51%]
tests\test_database_indexes.py ..                      [ 58%]
tests\test_events_create.py .......                    [ 80%]
tests\test_events_list.py .....                        [ 96%]
tests\test_health.py .                                 [100%] 

==================== 31 passed in 11.64s ==================== 
PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend>

This output is correct for the refactor half of Step 31: 31 passed, and the same number as before, so moving make_event into tests\helpers.py changed nothing. The list shows no test_events_search.py, so the new red test isn't in the project yet. That is expected if you only ran the refactor so far.

1. Commit the refactor first
powershell
git add .
git commit -m "refactor: share the make_event test helper" -m "REFACTOR: moved make_event into tests/helpers.py and let it accept field overrides, because the search tests need events with different names, venues, categories, dates and prices. No test logic changed and all tests still pass. Used an AI assistant to suggest the helper." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push
2. Now add the red test

Create backend\tests\test_events_search.py:

python
from datetime import timedelta

from tests.helpers import make_event


def test_search_by_name_matches_part_of_the_name_ignoring_case(
    client, db, user_headers
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), name="Rock Night"))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), name="Jazz Evening"))

    response = client.get(
        "/api/events/search", params={"name": "rock"}, headers=user_headers
    )

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["EVT001"]

Run:

powershell
pytest

This time you should see tests\test_events_search.py F in the list and 1 failed, 31 passed, with assert 404 == 200. If pytest fails with ModuleNotFoundError: No module named 'tests', it means tests\__init__.py is missing. We created it in Step 0, so check that it exists, since the import from tests.helpers import ... needs it.

Then commit the red:

powershell
git add .
git commit -m "test: add failing test for searching events by name" -m "RED: GET /api/events/search?name=rock should return only the events whose name contains the text, ignoring capital letters. It fails with 404 because the search route does not exist yet. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

Paste the new pytest output, or just say "red done", and I'll give you Step 31 GREEN.

not show the step 31 RED 
PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend> pytest
==================== test session starts ====================
platform win32 -- Python 3.13.3, pytest-8.3.5, pluggy-1.5.0   
rootdir: C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.9.0, cov-7.1.0
collected 31 items                                               

tests\test_auth_login.py ...                           [  9%]    
tests\test_auth_me.py ......                           [ 29%]    
1%]
tests\test_database_indexes.py ..                      [ 58%]
tests\test_events_create.py .......                    [ 80%]
tests\test_events_list.py .....                        [ 96%]
tests\test_health.py .                                 [100%]

==================== 31 passed in 11.64s ====================
PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend> pytest
=================== test session starts ===================
platform win32 -- Python 3.13.3, pytest-8.3.5, pluggy-1.5.0 
rootdir: C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.9.0, cov-7.1.0
collected 31 items                                         

tests\test_auth_login.py ...                         [  9%]
tests\test_auth_me.py ......                         [ 29%]
tests\test_auth_register.py .......                  [ 51%]
tests\test_database_indexes.py ..                    [ 58%]
tests\test_events_create.py .......                  [ 80%]
tests\test_events_list.py .....                      [ 96%]
tests\test_health.py .                               [100%] 

=================== 31 passed in 11.39s =================== 
PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend> pytest
=================== test session starts ===================
platform win32 -- Python 3.13.3, pytest-8.3.5, pluggy-1.5.0 
rootdir: C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.9.0, cov-7.1.0
collected 31 items                                         

tests\test_auth_login.py ...                         [  9%]
tests\test_auth_me.py ......                         [ 29%]
tests\test_auth_register.py .......                  [ 51%]
tests\test_database_indexes.py ..                    [ 58%]
tests\test_events_create.py .......                  [ 80%]
tests\test_events_list.py .....                      [ 96%]
tests\test_health.py .                               [100%] 

=================== 31 passed in 11.68s =================== 
PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend>

All three runs collect 31 items and none of them lists test_events_search.py, so pytest can't see the new file. The red test isn't a failing test yet. It just isn't in the right place. It is one of these:

The file was saved in a different folder (not backend\tests).
The name is slightly off, for example test_events_search.py.txt, which Notepad often adds.
It was saved in the other copy of the project we had earlier.
1. Find out where the file went

Run this from the backend folder:

powershell
dir tests
Get-ChildItem C:\Users\[REDACTED] -Recurse -Filter "test_events_search*" -ErrorAction SilentlyContinue | Select-Object FullName

The first command should list test_events_search.py next to test_events_list.py. The second shows every copy of the file on your machine, so you can see which folder it ended up in.

2. Create it directly in the right place

If the file isn't in backend\tests, this command writes it there for you and avoids any editor naming problem:

powershell
@'
from datetime import timedelta

from tests.helpers import make_event


def test_search_by_name_matches_part_of_the_name_ignoring_case(
    client, db, user_headers
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), name="Rock Night"))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), name="Jazz Evening"))

    response = client.get(
        "/api/events/search", params={"name": "rock"}, headers=user_headers
    )

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["EVT001"]
'@ | Set-Content -Path tests\test_events_search.py -Encoding utf8

If you already have a stray copy in another folder, delete that copy so you don't get confused later.

3. Check that pytest sees it
powershell
pytest

Now you should see a new line tests\test_events_search.py F and 1 failed, 31 passed, with assert 404 == 200. That is the correct red.

Then commit and push it:

powershell
git add .
git commit -m "test: add failing test for searching events by name" -m "RED: GET /api/events/search?name=rock should return only the events whose name contains the text, ignoring capital letters. It fails with 404 because the search route does not exist yet. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

Paste the new pytest output, or tell me what dir tests shows, and I'll give you Step 31 GREEN.

next

If pytest still doesn't show test_events_search.py failing with 404 == 200, fix that first using my last message. Green only makes sense after you've seen the red.

Step 31: GREEN, search by name

We write only what the test needs: a service function that filters by name, and a GET /api/events/search route that requires a login. Venue, category, date range and price range come from later tests.

1. In backend\app\services\event_service.py, add this import at the top, with the other imports:

python
import re

Then add this function after list_events:

python
def search_events(db: Database, name: str | None = None) -> list[EventResponse]:
    """Return events matching the search, soonest first."""
    query: dict = {}
    if name:
        # re.escape makes the text match literally, so characters like "." or "("
        # typed by a user can't change the meaning of the search.
        query["name"] = {"$regex": re.escape(name), "$options": "i"}
    cursor = db.events.find(query).sort("starts_at", ASCENDING)
    return [to_event_response(event) for event in cursor]

2. In backend\app\routers\events.py, add this route at the end of the file:

python
@router.get(
    "/events/search",
    response_model=list[EventResponse],
    dependencies=[Depends(get_current_user)],
)
def search_events(name: str | None = None, db: Database = Depends(get_db)):
    """Search events. Any logged-in user may call this."""
    return event_service.search_events(db, name)

Run:

powershell
pytest

You should see 32 passed.

Commit and push:

powershell
git add .
git commit -m "feat: add event search by name" -m "GREEN: GET /api/events/search?name=... returns the events whose name contains the text, ignoring capital letters, soonest first. The text is escaped so it is matched literally. Venue, category, date range and price range will be driven by the next tests. Used an AI assistant to write the service function and route." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"$regex with the i option gives case-insensitive partial matching inside MongoDB, so rock finds Rock Night."
"I wrap the user's text in re.escape. Without it, someone could type .* and match every event, or a broken pattern like ( and crash the query. It is a small defense against regex injection."
"The search route is declared as its own path. When I add GET /events/{id} later, /events/search has to come first, or FastAPI would read the word 'search' as an id."
"The commit message lists what is not built yet, so the history stays honest about small steps."

Run pytest, and when you see 32 passed, say "next". The Refactor step has real work this time: list_events and search_events both sort and map the same way. After that I'll add a characterization test that special characters like . are matched literally, which proves the re.escape line matters.

next

Step 31: REFACTOR, one shared "find and sort" helper

list_events and search_events now end with the same two lines: find, sort soonest first, map to responses. The upcoming filter and the search filter are different, but the sorting and mapping is the same. Venue, category, date and price search will repeat it again, so we give it one name now.

Replace backend\app\services\event_service.py:

python
import re
from datetime import datetime, timezone

from pymongo import ASCENDING
from pymongo.database import Database

from app.database import insert_unique
from app.errors import EventCodeAlreadyExistsError
from app.schemas import EventCreate, EventResponse


def create_event(db: Database, data: EventCreate) -> EventResponse:
    """Save a new event and return it with its generated id."""
    if db.events.find_one({"code": data.code}):
        raise EventCodeAlreadyExistsError()

    document = data.model_dump()
    insert_unique(db.events, document, EventCodeAlreadyExistsError)
    return to_event_response(document)


def list_events(db: Database) -> list[EventResponse]:
    """Return the events that have not started yet, soonest first."""
    upcoming = {"starts_at": {"$gt": datetime.now(timezone.utc)}}
    return _find_events(db, upcoming)


def search_events(db: Database, name: str | None = None) -> list[EventResponse]:
    """Return events matching the search, soonest first."""
    query: dict = {}
    if name:
        # re.escape makes the text match literally, so characters like "." or "("
        # typed by a user can't change the meaning of the search.
        query["name"] = {"$regex": re.escape(name), "$options": "i"}
    return _find_events(db, query)


def to_event_response(event: dict) -> EventResponse:
    """Turn a stored event document into the details we send out."""
    return EventResponse(
        id=str(event["_id"]),
        code=event["code"],
        name=event["name"],
        venue=event["venue"],
        category=event["category"],
        starts_at=event["starts_at"],
        ticket_price=event["ticket_price"],
        seats_available=event["seats_available"],
    )


def _find_events(db: Database, query: dict) -> list[EventResponse]:
    """Run a query on events and return the matches, soonest first."""
    cursor = db.events.find(query).sort("starts_at", ASCENDING)
    return [to_event_response(event) for event in cursor]

Don't touch the tests. Run:

powershell
pytest

You must still see 32 passed.

powershell
git add .
git commit -m "refactor: share one find-and-sort helper between list and search" -m "REFACTOR: list_events and search_events both sorted by start time and mapped results the same way, so that now lives in _find_events. Each function only builds its own query. Behavior is unchanged and all tests still pass. Used an AI assistant to suggest the helper." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push
Step 32: lock in that special characters are searched literally

I promised this test. It will pass immediately, because re.escape is already in the code. It is a characterization test, like the earlier security tests. Without the escape, a search for . would match every event, since . in a regex means "any character".

Add this to the end of backend\tests\test_events_search.py:

python
def test_search_treats_special_characters_literally(client, db, user_headers):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), name="Rock Night"))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), name="Dr. Who Live"))

    response = client.get(
        "/api/events/search", params={"name": "."}, headers=user_headers
    )

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["EVT002"]

Run pytest. You should see 33 passed.

Prove it can fail. Your refactor is committed, so you can safely break things. In event_service.py, change re.escape(name) to just name, then run pytest. The new test must fail, because . now matches both events. Then undo:

powershell
git restore app\services\event_service.py
pytest

You must be back to 33 passed.

powershell
git add .
git commit -m "test: lock in that search matches special characters literally" -m "Characterization test: it passes immediately because the search text is already escaped. A search for a dot returns only the event with a dot in its name. Verified it can fail by temporarily removing the escaping, then reverting. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"A regular expression treats characters like ., * and ( as commands. If I pass user text into one without escaping it, a user can change the search, return everything, or crash the query. re.escape turns the text into plain letters."
"I broke the code on purpose, watched the test fail, and reverted. A security test that has never failed might test nothing."
"I extracted _find_events only after the same lines appeared twice, and I waited for the next search filters to prove it was worth it."

A decision to make. search_events currently also returns past events, while the list only shows upcoming ones. The assignment doesn't say which one it wants. For a booking site, search that shows events nobody can book is confusing, so my plan is to make search upcoming-only, with its own failing test. Tell me if you'd rather keep past events in search results.

Say "next" when you see 33 passed again. The next cycle is search by venue, with a failing test first.

next

Check that pytest shows 33 passed after the revert from the last step. Then continue.

Step 33: RED, search by venue

Venue works like name: part of the text, ignoring capital letters, so arena finds City Arena. The two events have different venues, so only a real venue filter can pass.

Add this to the end of backend\tests\test_events_search.py:

python
def test_search_by_venue_matches_part_of_the_venue_ignoring_case(
    client, db, user_headers
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), venue="City Arena"))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), venue="Lake Hall"))

    response = client.get(
        "/api/events/search", params={"venue": "arena"}, headers=user_headers
    )

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["EVT001"]

Run:

powershell
pytest

You should see 1 failed, 33 passed. The failure is an assert that shows both events came back:

assert ['EVT001', 'EVT002'] == ['EVT001']

That is the correct red. This time it is not a 404. The route exists, but it ignores the venue parameter, so it returns every event.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for searching events by venue" -m "RED: GET /api/events/search?venue=arena should return only the events whose venue contains the text, ignoring capital letters. It fails because the venue parameter is ignored and every event is returned. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Venue is the second search field. I add one filter per cycle, so a failing test always points at exactly one rule."
"The failure is informative. FastAPI ignores query parameters it doesn't know, so the API quietly returned everything. That is a good example of why the test needs two events with different venues. With one event it would pass by accident."
"I use the same matching as name (partial, case-insensitive), so users get one consistent search behavior."

Run pytest, confirm 1 failed, 33 passed with ['EVT001', 'EVT002'] == ['EVT001'], and say "next". Step 33 GREEN adds the venue parameter. The refactor after it will remove the "build a text filter" code that name and venue would otherwise repeat.

next

Step 33: GREEN, search by venue

We write only what the test needs. The service gets a venue filter, and the route passes the new query parameter through. The text filter is copied from the name filter, and the refactor step will merge the two.

1. In backend\app\services\event_service.py, replace only the search_events function:

python
def search_events(
    db: Database, name: str | None = None, venue: str | None = None
) -> list[EventResponse]:
    """Return events matching the search, soonest first."""
    query: dict = {}
    if name:
        # re.escape makes the text match literally, so characters like "." or "("
        # typed by a user can't change the meaning of the search.
        query["name"] = {"$regex": re.escape(name), "$options": "i"}
    if venue:
        query["venue"] = {"$regex": re.escape(venue), "$options": "i"}
    return _find_events(db, query)

2. In backend\app\routers\events.py, replace only the search_events route function (keep its decorator as it is):

python
def search_events(
    name: str | None = None,
    venue: str | None = None,
    db: Database = Depends(get_db),
):
    """Search events. Any logged-in user may call this."""
    return event_service.search_events(db, name, venue)

Run:

powershell
pytest

You should see 34 passed.

Commit and push:

powershell
git add .
git commit -m "feat: add event search by venue" -m "GREEN: GET /api/events/search?venue=... returns the events whose venue contains the text, ignoring capital letters. It reuses the escaped, case-insensitive matching used for names. The text filter is duplicated for now and will be merged in the refactor step. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Each search field is its own optional parameter. If a parameter isn't sent, its filter isn't added, so the search narrows down only by what the user typed."
"When both name and venue are sent, MongoDB treats the two conditions as AND, so an event must match both. I'll add a test for that combination after the simple filters work."
"I copied the name filter on purpose. With only two copies, I can see what really repeats, and I merge them in the refactor step while the tests protect me."

Run pytest, and when you see 34 passed, say "next". The Refactor step turns the two repeated text filters into one small helper. After that comes search by category, with a failing test first.

next

Step 33: REFACTOR, one helper for text filters

The name and venue filters are the same three lines with a different field. Category search is next, and it needs the same matching again, so we give this logic one name now.

Replace backend\app\services\event_service.py:

python
import re
from datetime import datetime, timezone

from pymongo import ASCENDING
from pymongo.database import Database

from app.database import insert_unique
from app.errors import EventCodeAlreadyExistsError
from app.schemas import EventCreate, EventResponse


def create_event(db: Database, data: EventCreate) -> EventResponse:
    """Save a new event and return it with its generated id."""
    if db.events.find_one({"code": data.code}):
        raise EventCodeAlreadyExistsError()

    document = data.model_dump()
    insert_unique(db.events, document, EventCodeAlreadyExistsError)
    return to_event_response(document)


def list_events(db: Database) -> list[EventResponse]:
    """Return the events that have not started yet, soonest first."""
    upcoming = {"starts_at": {"$gt": datetime.now(timezone.utc)}}
    return _find_events(db, upcoming)


def search_events(
    db: Database, name: str | None = None, venue: str | None = None
) -> list[EventResponse]:
    """Return events matching the search, soonest first."""
    query: dict = {}
    if name:
        query["name"] = _contains_text(name)
    if venue:
        query["venue"] = _contains_text(venue)
    return _find_events(db, query)


def to_event_response(event: dict) -> EventResponse:
    """Turn a stored event document into the details we send out."""
    return EventResponse(
        id=str(event["_id"]),
        code=event["code"],
        name=event["name"],
        venue=event["venue"],
        category=event["category"],
        starts_at=event["starts_at"],
        ticket_price=event["ticket_price"],
        seats_available=event["seats_available"],
    )


def _contains_text(text: str) -> dict:
    """Filter for 'contains this text', ignoring capital letters."""
    # re.escape makes the text match literally, so characters like "." or "("
    # typed by a user can't change the meaning of the search.
    return {"$regex": re.escape(text), "$options": "i"}


def _find_events(db: Database, query: dict) -> list[EventResponse]:
    """Run a query on events and return the matches, soonest first."""
    cursor = db.events.find(query).sort("starts_at", ASCENDING)
    return [to_event_response(event) for event in cursor]

Don't touch the tests. Run:

powershell
pytest

You must still see 34 passed. The special-characters test from last time also guards the helper.

powershell
git add .
git commit -m "refactor: share one text filter between name and venue search" -m "REFACTOR: the escaped, case-insensitive 'contains text' filter was written twice, so it now lives in _contains_text and search_events only decides which fields to filter. Behavior is unchanged and all tests still pass. Used an AI assistant to suggest the helper." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview: "I copied the filter once to see what really repeated, then merged it while the tests protected me. The helper keeps the re.escape safety in one place, so every new text filter gets it for free."

Step 34: RED, search by category

Categories are a short list of labels (concert, conference, sports, theatre). That makes this different from name and venue. Matching part of the text would be wrong, because con would find both concerts and conferences. So the rule is: the whole category must match, ignoring capital letters. The test searches CONCERT in capitals and expects the event stored as concert.

Add this to the end of backend\tests\test_events_search.py:

python
def test_search_by_category_matches_the_whole_category_ignoring_case(
    client, db, user_headers
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), category="concert"))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), category="sports"))

    response = client.get(
        "/api/events/search", params={"category": "CONCERT"}, headers=user_headers
    )

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["EVT001"]

Run:

powershell
pytest

You should see 1 failed, 34 passed, with:

assert ['EVT001', 'EVT002'] == ['EVT001']

That is the correct red. The category parameter is ignored, so both events come back.

powershell
git add .
git commit -m "test: add failing test for searching events by category" -m "RED: GET /api/events/search?category=CONCERT should return only the events in that category, ignoring capital letters. Categories are labels, so the whole value must match. It fails because the category parameter is ignored and every event is returned. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Name and venue are free text, so partial matching helps. Category is a short label, so partial matching would give surprising results. I chose a different rule for it, and I can explain why."
"I'll add a test later that con does not match concert, so the whole-label rule is pinned down."
"This is still a product decision the assignment leaves open, so I wrote it in the commit message."

Run pytest, confirm 1 failed, 34 passed with ['EVT001', 'EVT002'] == ['EVT001'], and say "next" for Step 34 GREEN. I still owe you your answer on whether search should show past events, and I'll bring it up again when the date filters arrive.

next

Step 34: GREEN, search by category

For category the whole value must match, ignoring capital letters. We do that with a regular expression anchored at both ends: ^ means "starts here" and $ means "ends here". As in the last cycle, we write it inline first and tidy it in the refactor step.

1. In backend\app\services\event_service.py, replace only the search_events function:

python
def search_events(
    db: Database,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
) -> list[EventResponse]:
    """Return events matching the search, soonest first."""
    query: dict = {}
    if name:
        query["name"] = _contains_text(name)
    if venue:
        query["venue"] = _contains_text(venue)
    if category:
        # The anchors ^ and $ make the whole value match, not just a part of it.
        query["category"] = {"$regex": f"^{re.escape(category)}$", "$options": "i"}
    return _find_events(db, query)

2. In backend\app\routers\events.py, replace only the search_events route function (keep its decorator as it is):

python
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    db: Database = Depends(get_db),
):
    """Search events. Any logged-in user may call this."""
    return event_service.search_events(db, name, venue, category)

Run:

powershell
pytest

You should see 35 passed.

Commit and push:

powershell
git add .
git commit -m "feat: add event search by category" -m "GREEN: GET /api/events/search?category=... returns the events whose category equals the given value, ignoring capital letters. The whole value must match, because categories are short labels. The anchored pattern is written inline for now and will be tidied in the refactor step. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Name and venue use 'contains', and category uses 'equals'. The only difference in the query is the ^ and $ anchors around the escaped text."
"I still use re.escape, so the safety rule from the name search applies here too."
"The simple test passes, but it doesn't prove that con is rejected. That rule gets its own test in a moment, as a characterization test, because the anchors already make it true."

Run pytest, and when you see 35 passed, say "next". The Refactor step turns the anchored pattern into a small helper, next to _contains_text. After that I'll add the characterization test that a partial category like con does not match concert, and we'll break the code on purpose to prove the test can fail.

next

Step 34: REFACTOR, a helper for "equals this text"

The anchored pattern sits inline in search_events, next to a helper for the other kind of match. We give it the same treatment, so search_events only decides which fields to filter and the helpers say how.

Replace backend\app\services\event_service.py:

python
import re
from datetime import datetime, timezone

from pymongo import ASCENDING
from pymongo.database import Database

from app.database import insert_unique
from app.errors import EventCodeAlreadyExistsError
from app.schemas import EventCreate, EventResponse


def create_event(db: Database, data: EventCreate) -> EventResponse:
    """Save a new event and return it with its generated id."""
    if db.events.find_one({"code": data.code}):
        raise EventCodeAlreadyExistsError()

    document = data.model_dump()
    insert_unique(db.events, document, EventCodeAlreadyExistsError)
    return to_event_response(document)


def list_events(db: Database) -> list[EventResponse]:
    """Return the events that have not started yet, soonest first."""
    upcoming = {"starts_at": {"$gt": datetime.now(timezone.utc)}}
    return _find_events(db, upcoming)


def search_events(
    db: Database,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
) -> list[EventResponse]:
    """Return events matching the search, soonest first."""
    query: dict = {}
    if name:
        query["name"] = _contains_text(name)
    if venue:
        query["venue"] = _contains_text(venue)
    if category:
        query["category"] = _equals_text(category)
    return _find_events(db, query)


def to_event_response(event: dict) -> EventResponse:
    """Turn a stored event document into the details we send out."""
    return EventResponse(
        id=str(event["_id"]),
        code=event["code"],
        name=event["name"],
        venue=event["venue"],
        category=event["category"],
        starts_at=event["starts_at"],
        ticket_price=event["ticket_price"],
        seats_available=event["seats_available"],
    )


def _contains_text(text: str) -> dict:
    """Filter for 'contains this text', ignoring capital letters."""
    # re.escape makes the text match literally, so characters like "." or "("
    # typed by a user can't change the meaning of the search.
    return {"$regex": re.escape(text), "$options": "i"}


def _equals_text(text: str) -> dict:
    """Filter for 'is exactly this text', ignoring capital letters."""
    # The anchors ^ and $ make the whole value match, not just a part of it.
    return {"$regex": f"^{re.escape(text)}$", "$options": "i"}


def _find_events(db: Database, query: dict) -> list[EventResponse]:
    """Run a query on events and return the matches, soonest first."""
    cursor = db.events.find(query).sort("starts_at", ASCENDING)
    return [to_event_response(event) for event in cursor]

Don't touch the tests. Run:

powershell
pytest

You must still see 35 passed.

powershell
git add .
git commit -m "refactor: name the exact-match text filter used for categories" -m "REFACTOR: moved the anchored, case-insensitive pattern into _equals_text next to _contains_text, so search_events only decides which fields to filter. Behavior is unchanged and all tests still pass. Used an AI assistant to suggest the helper." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push
Step 35: lock in that a partial category does not match

As promised, this test passes immediately, because the anchors already make the whole label necessary. It is a characterization test that pins the rule down. Without it, someone could remove the anchors and nothing would fail.

Add this to the end of backend\tests\test_events_search.py:

python
def test_search_by_category_does_not_match_part_of_a_category(
    client, db, user_headers
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), category="concert"))

    response = client.get(
        "/api/events/search", params={"category": "con"}, headers=user_headers
    )

    assert response.status_code == 200
    assert response.json() == []

Run pytest. You should see 36 passed.

Prove it can fail. The refactor is committed, so you can safely break things. In event_service.py, inside _equals_text, change the return line to remove the anchors:

python
    return {"$regex": re.escape(text), "$options": "i"}

Run pytest. The new test must fail, because con now matches concert. Then undo:

powershell
git restore app\services\event_service.py
pytest

You must be back to 36 passed.

powershell
git add .
git commit -m "test: lock in that category search needs the whole category" -m "Characterization test: it passes immediately because the pattern is anchored at both ends. A search for 'con' does not find a 'concert' event. Verified it can fail by temporarily removing the anchors, then reverting. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Two helpers, two meanings: _contains_text for free text and _equals_text for labels. The names say what the search does, so search_events reads like the requirement."
"The category test checks for an empty list, not just a status code. An empty result is a real answer, and the test proves the filter excludes things, not only includes them."
"I broke the anchors on purpose and watched the test fail. I do that for every rule I pin down after the fact, so I know the test guards something."

Say "next" when you see 36 passed again. The next cycle is search by price range: min_price and max_price, with a failing test first. Date range follows after that.

next

Check first that pytest shows 36 passed after the revert from the last step. Then continue.

Step 36: RED, search by price range

The assignment lists a price range, so the search takes two optional parameters: min_price and max_price. The test uses three events priced low, middle and high, and asks for a range that only the middle one falls into. That way a search that ignores a bound can't pass by accident.

Add this to the end of backend\tests\test_events_search.py:

python
def test_search_by_price_range_returns_only_events_inside_it(
    client, db, user_headers
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), ticket_price=100))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), ticket_price=500))
    db.events.insert_one(make_event("EVT003", timedelta(days=30), ticket_price=900))

    response = client.get(
        "/api/events/search",
        params={"min_price": 200, "max_price": 600},
        headers=user_headers,
    )

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["EVT002"]

Run:

powershell
pytest

You should see 1 failed, 36 passed, with:

assert ['EVT001', 'EVT002', 'EVT003'] == ['EVT002']

That is the correct red. The route doesn't know the two price parameters yet, so it ignores them and returns every event.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for searching events by price range" -m "RED: GET /api/events/search?min_price=200&max_price=600 should return only the events whose ticket price is inside the range. It fails because both parameters are ignored and every event is returned. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The test has three prices: one below the range, one inside and one above. It proves both bounds work, because a missing minimum would let the 100 event in, and a missing maximum would let the 900 event in."
"I send both bounds in this first test, because a range is the requirement in the assignment. Using only one bound, or none, gets its own tests."
"Whether the edges are included (a 200 event for min_price=200) is a product decision. I plan to include them, since 'from 200 to 600' normally means 200 counts, and I'll pin that down with its own test."

Run pytest, confirm 1 failed, 36 passed with ['EVT001', 'EVT002', 'EVT003'] == ['EVT002'], and say "next" for Step 36 GREEN.

next

Step 36: GREEN, search by price range

The search takes two optional numbers. When they are present, we add a price condition to the query. MongoDB's $gte means "greater than or equal to" and $lte means "less than or equal to", so both edges are included, which is the rule I proposed.

1. In backend\app\services\event_service.py, replace only the search_events function:

python
def search_events(
    db: Database,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
) -> list[EventResponse]:
    """Return events matching the search, soonest first."""
    query: dict = {}
    if name:
        query["name"] = _contains_text(name)
    if venue:
        query["venue"] = _contains_text(venue)
    if category:
        query["category"] = _equals_text(category)
    if min_price is not None:
        query.setdefault("ticket_price", {})["$gte"] = min_price
    if max_price is not None:
        query.setdefault("ticket_price", {})["$lte"] = max_price
    return _find_events(db, query)

I check is not None and not just if min_price:, because 0 is a real value ("free events or more") and Python treats 0 as false. setdefault creates the ticket_price condition the first time and adds to it the second time, so both bounds end up in one condition.

2. In backend\app\routers\events.py, replace only the search_events route function (keep its decorator as it is):

python
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    db: Database = Depends(get_db),
):
    """Search events. Any logged-in user may call this."""
    return event_service.search_events(
        db, name, venue, category, min_price, max_price
    )

Run:

powershell
pytest

You should see 37 passed.

Commit and push:

powershell
git add .
git commit -m "feat: add event search by price range" -m "GREEN: GET /api/events/search accepts min_price and max_price and returns only events whose ticket price is inside the range, with both edges included. A bound of 0 counts as a real value. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Each bound is optional. If the user sends only min_price, only the lower condition is added, and the query adds exactly what the user asked for."
"I wrote is not None and not if min_price:. A minimum of 0 is a real choice, and plain if would silently ignore it. It is a classic Python trap."
"The database filters, not Python, so only matching events leave the database."
"The edges are included, so min_price=500 finds a 500 event. I haven't pinned that with a test yet. I will add tests for the edges and for a single bound, because they are cheap and prove the behavior."

Run pytest, and when you see 37 passed, say "next". The Refactor step is a quick look. After that I'll add the characterization tests for the edges (a price of exactly 200 and exactly 600) and for sending only one bound, breaking the code on purpose to show they can fail. Then the last search filter: the date range.

next

Step 36: REFACTOR, nothing yet

I checked search_events. The price part uses setdefault twice, which is slightly clumsy, but pulling it into a helper now would be a guess. The date range is next, and it is the same kind of filter, a lower bound and an upper bound on one field. Once that exists, I'll look at both together and decide what really repeats. The function also now takes five parameters, and the date range will add two more. If that feels too long then, I'll group them into one object. So there is no refactor commit this time. Make sure your Green commit is pushed.

Step 37: lock in the price edges, single bounds and zero

As promised, these tests pass immediately, because the code already behaves this way. They pin down three details that are easy to break by accident:

A price exactly on a bound is included ($gte / $lte, not $gt / $lt).
Sending only one bound works.
A max_price of 0 is a real value, not "no filter".

First add import pytest at the top of backend\tests\test_events_search.py, with the other imports. Then add this to the end of the file:

python
def test_price_range_includes_events_priced_exactly_on_the_edges(
    client, db, user_headers
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), ticket_price=199))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), ticket_price=200))
    db.events.insert_one(make_event("EVT003", timedelta(days=30), ticket_price=600))
    db.events.insert_one(make_event("EVT004", timedelta(days=40), ticket_price=601))

    response = client.get(
        "/api/events/search",
        params={"min_price": 200, "max_price": 600},
        headers=user_headers,
    )

    assert [event["code"] for event in response.json()] == ["EVT002", "EVT003"]


@pytest.mark.parametrize(
    "params, expected_codes",
    [
        ({"min_price": 300}, ["EVT002", "EVT003"]),
        ({"max_price": 300}, ["EVT001"]),
    ],
)
def test_price_search_works_with_only_one_bound(
    client, db, user_headers, params, expected_codes
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), ticket_price=100))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), ticket_price=500))
    db.events.insert_one(make_event("EVT003", timedelta(days=30), ticket_price=900))

    response = client.get("/api/events/search", params=params, headers=user_headers)

    assert [event["code"] for event in response.json()] == expected_codes


def test_a_max_price_of_zero_finds_only_free_events(client, db, user_headers):
    db.events.insert_one(make_event("EVT001", timedelta(days=10), ticket_price=0))
    db.events.insert_one(make_event("EVT002", timedelta(days=20), ticket_price=100))

    response = client.get(
        "/api/events/search", params={"max_price": 0}, headers=user_headers
    )

    assert [event["code"] for event in response.json()] == ["EVT001"]

Run:

powershell
pytest

You should see 41 passed (one edge test, two single-bound cases, one zero test).

Prove they can fail

Do these two experiments one at a time, and undo each before the next.

Experiment 1: edges. In event_service.py, change "$gte" to "$gt". Run pytest. The edge test must fail, because the 200 event is now left out. Then:

powershell
git restore app\services\event_service.py

Experiment 2: zero. In event_service.py, change if max_price is not None: to if max_price:. Run pytest. The zero test must fail, because 0 is treated as "no filter" and both events come back. Then:

powershell
git restore app\services\event_service.py
pytest

You must be back to 41 passed.

Commit and push:

powershell
git add .
git commit -m "test: lock in price search edges, single bounds and a zero maximum" -m "Characterization tests: they pass immediately because the price filter already includes both edges, works with one bound, and treats 0 as a real value. Verified they can fail by temporarily changing $gte to $gt and by replacing the 'is not None' check with a plain truth check, then reverting. Used an AI assistant to write the tests." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Edges are where range bugs live. I picked prices one below, exactly on, and one above each bound, so a change from 'or equal' to 'strictly' is caught."
"Zero is the classic Python trap. if max_price: treats 0 as 'not sent', so a search for free events would silently return everything. The test uses a free event next to a paid one, so it fails if that mistake comes back."
"I broke the code in two different ways, one per rule, and watched the right test fail each time. That proves each test guards what its name says."

Say "next" when you see 41 passed again. The next cycle is search by date range, with a failing test first. I also owe you the open question from before: should search show past events, since the list doesn't? Date filters are where that decision matters, so I'll ask it there.

next

Check first that pytest shows 41 passed after the last revert. Then continue.

Step 38: RED, search by date range

The last search filter from the assignment. It takes two optional parameters, date_from and date_to, written as plain dates like 2027-01-15. A few decisions, which I'll also put in the commit message:

Both days are included. An event at 8 pm on date_to still counts.
Dates are read as UTC days, the same timezone the API already uses everywhere.
The test puts events at noon UTC, so it can't fail by accident when you run it close to midnight.

First, change the import at the top of backend\tests\test_events_search.py:

python
from datetime import datetime, timedelta, timezone

Then add this to the end of the file:

python
def noon_in(days: int) -> datetime:
    """Noon UTC, the given number of days from today."""
    day = datetime.now(timezone.utc) + timedelta(days=days)
    return day.replace(hour=12, minute=0, second=0, microsecond=0)


def test_search_by_date_range_returns_only_events_inside_it(
    client, db, user_headers
):
    for code, days in [("EVT001", 10), ("EVT002", 15), ("EVT003", 20)]:
        db.events.insert_one(
            make_event(code, timedelta(days=days), starts_at=noon_in(days))
        )

    response = client.get(
        "/api/events/search",
        params={
            "date_from": noon_in(13).date().isoformat(),
            "date_to": noon_in(17).date().isoformat(),
        },
        headers=user_headers,
    )

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["EVT002"]

Run:

powershell
pytest

You should see 1 failed, 41 passed, with:

assert ['EVT001', 'EVT002', 'EVT003'] == ['EVT002']

That is the correct red. The two date parameters are ignored, so every event comes back.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for searching events by date range" -m "RED: GET /api/events/search?date_from=...&date_to=... should return only the events starting inside the range. Both days are included and dates are read as UTC days. It fails because both parameters are ignored and every event is returned. Test events start at noon UTC so the test cannot flip near midnight. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Three events at different distances from today, and a range that catches only the middle one. A search that ignores either end fails."
"The users send plain dates, but events store exact times. So 'to the 17th' has to mean 'until the end of the 17th', and I'll test the edge days in their own cycle."
"Tests that depend on 'now' can flake around midnight. I fixed the event times at noon so the test gives the same answer at any time of day."

Run pytest, confirm 1 failed, 41 passed with the three-codes assertion, and say "next" for Step 38 GREEN.

One question for you, which doesn't block this step: should search show past events? Right now it does, and the list doesn't. For a booking site, I'd lean towards upcoming-only, so users never see events they can't book. Tell me which you prefer before we finish the date filters.

next

Step 38: GREEN, search by date range

We write only what the test needs. The route accepts two optional dates, and the service turns them into a time window in UTC. The start date is the beginning of its day. For the end date we use "before the start of the next day", which includes the whole last day without having to guess the final millisecond.

1. In backend\app\services\event_service.py, replace the first import line with:

python
from datetime import date, datetime, time, timedelta, timezone

Then replace only the search_events function:

python
def search_events(
    db: Database,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> list[EventResponse]:
    """Return events matching the search, soonest first."""
    query: dict = {}
    if name:
        query["name"] = _contains_text(name)
    if venue:
        query["venue"] = _contains_text(venue)
    if category:
        query["category"] = _equals_text(category)
    if min_price is not None:
        query.setdefault("ticket_price", {})["$gte"] = min_price
    if max_price is not None:
        query.setdefault("ticket_price", {})["$lte"] = max_price
    if date_from is not None:
        start = datetime.combine(date_from, time.min, tzinfo=timezone.utc)
        query.setdefault("starts_at", {})["$gte"] = start
    if date_to is not None:
        # Everything before the start of the next day, so the last day is included.
        day_after = date_to + timedelta(days=1)
        end = datetime.combine(day_after, time.min, tzinfo=timezone.utc)
        query.setdefault("starts_at", {})["$lt"] = end
    return _find_events(db, query)

2. In backend\app\routers\events.py, add this import at the top, with the other imports:

python
from datetime import date

Then replace only the search_events route function (keep its decorator as it is):

python
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: Database = Depends(get_db),
):
    """Search events. Any logged-in user may call this."""
    return event_service.search_events(
        db,
        name=name,
        venue=venue,
        category=category,
        min_price=min_price,
        max_price=max_price,
        date_from=date_from,
        date_to=date_to,
    )

I switched the call to named arguments, because with seven filters a call like search_events(db, a, b, c, d, e, f, g) is easy to get wrong.

Run:

powershell
pytest

You should see 42 passed.

Commit and push:

powershell
git add .
git commit -m "feat: add event search by date range" -m "GREEN: GET /api/events/search accepts date_from and date_to and returns events starting inside the range. Dates are read as UTC days and both days are included. A text that is not a date gets FastAPI's automatic 422. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"FastAPI turns the date type into a real date for me, and rejects text like abc with a 422 before my code runs."
"A date has no time, but events store an exact time. 'Up to the 17th' must include an event at 8 pm on the 17th. So I filter with 'before the start of the 18th' instead of 'before 23:59:59', which could miss events in the last second."
"Days are UTC days, because the whole API uses UTC. If the product served one country, I would convert from that country's timezone, and I'd say so in the README."
"Like the price range, both ends are optional, and the edge days aren't pinned by a test yet. They're next."

Run pytest, and when you see 42 passed, say "next". The Refactor step has a real job: the price range and the date range now repeat the same "lower bound and upper bound on one field" pattern. After that I'll add characterization tests for the edge days, including an event late on the last day, with the usual break-it-on-purpose check.

I still need your answer on whether search should show past events. Tell me if you want to keep them in search. If I hear nothing, I'll make search upcoming-only, with its own failing test.

next

Step 38: REFACTOR, one helper for "from, to" ranges

The price range and the date range now do the same thing: they build a filter with an optional lower bound and an optional upper bound. The only difference is whether the upper bound is included ($lte for prices, $lt for dates, because we stop before the next day starts). We give that pattern one name.

I'm not grouping the seven parameters into one object yet. FastAPI's handling of query models is fiddly, and search_events is still readable because it uses named arguments.

Replace backend\app\services\event_service.py:

python
import re
from datetime import date, datetime, time, timedelta, timezone

from pymongo import ASCENDING
from pymongo.database import Database

from app.database import insert_unique
from app.errors import EventCodeAlreadyExistsError
from app.schemas import EventCreate, EventResponse


def create_event(db: Database, data: EventCreate) -> EventResponse:
    """Save a new event and return it with its generated id."""
    if db.events.find_one({"code": data.code}):
        raise EventCodeAlreadyExistsError()

    document = data.model_dump()
    insert_unique(db.events, document, EventCodeAlreadyExistsError)
    return to_event_response(document)


def list_events(db: Database) -> list[EventResponse]:
    """Return the events that have not started yet, soonest first."""
    upcoming = {"starts_at": {"$gt": datetime.now(timezone.utc)}}
    return _find_events(db, upcoming)


def search_events(
    db: Database,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> list[EventResponse]:
    """Return events matching the search, soonest first."""
    query: dict = {}
    if name:
        query["name"] = _contains_text(name)
    if venue:
        query["venue"] = _contains_text(venue)
    if category:
        query["category"] = _equals_text(category)

    price = _bounds(min_price, max_price)
    if price:
        query["ticket_price"] = price

    starts = _bounds(
        _start_of_day(date_from) if date_from is not None else None,
        # Everything before the start of the next day, so the last day is included.
        _start_of_day(date_to + timedelta(days=1)) if date_to is not None else None,
        upper_inclusive=False,
    )
    if starts:
        query["starts_at"] = starts

    return _find_events(db, query)


def to_event_response(event: dict) -> EventResponse:
    """Turn a stored event document into the details we send out."""
    return EventResponse(
        id=str(event["_id"]),
        code=event["code"],
        name=event["name"],
        venue=event["venue"],
        category=event["category"],
        starts_at=event["starts_at"],
        ticket_price=event["ticket_price"],
        seats_available=event["seats_available"],
    )


def _contains_text(text: str) -> dict:
    """Filter for 'contains this text', ignoring capital letters."""
    # re.escape makes the text match literally, so characters like "." or "("
    # typed by a user can't change the meaning of the search.
    return {"$regex": re.escape(text), "$options": "i"}


def _equals_text(text: str) -> dict:
    """Filter for 'is exactly this text', ignoring capital letters."""
    # The anchors ^ and $ make the whole value match, not just a part of it.
    return {"$regex": f"^{re.escape(text)}$", "$options": "i"}


def _bounds(lower=None, upper=None, upper_inclusive: bool = True) -> dict:
    """Filter for 'from lower to upper'. A missing bound is simply left out."""
    bounds: dict = {}
    if lower is not None:  # "is not None" so a bound of 0 still counts.
        bounds["$gte"] = lower
    if upper is not None:
        bounds["$lte" if upper_inclusive else "$lt"] = upper
    return bounds


def _start_of_day(day: date) -> datetime:
    """The first moment of the given day, in UTC."""
    return datetime.combine(day, time.min, tzinfo=timezone.utc)


def _find_events(db: Database, query: dict) -> list[EventResponse]:
    """Run a query on events and return the matches, soonest first."""
    cursor = db.events.find(query).sort("starts_at", ASCENDING)
    return [to_event_response(event) for event in cursor]

Don't touch the tests. Run:

powershell
pytest

You must still see 42 passed. The price edge tests and the date test now guard the shared helper from both sides.

powershell
git add .
git commit -m "refactor: share one range helper between price and date search" -m "REFACTOR: price and date search both built a filter with an optional lower and upper bound, so that now lives in _bounds, with _start_of_day for the date math. Behavior is unchanged and all tests still pass. Used an AI assistant to suggest the helpers." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push
Step 39: lock in the date edges and single bounds

As promised, these tests pass immediately, because the code already includes the whole first and last day. They catch the classic date-range bugs: leaving out the last day, or letting the day after in.

Add this to the end of backend\tests\test_events_search.py:

python
def at(days: int, hour: int, minute: int = 0) -> datetime:
    """A moment on the day that is `days` from today, in UTC."""
    day = datetime.now(timezone.utc) + timedelta(days=days)
    return day.replace(hour=hour, minute=minute, second=0, microsecond=0)


def test_date_range_includes_the_first_and_last_day_entirely(
    client, db, user_headers
):
    starts = {
        "BEFORE": at(9, 23, 59),  # last minute of the day before the range
        "FIRST": at(10, 0, 0),  # very start of the first day
        "LAST": at(12, 23, 59),  # last minute of the last day
        "AFTER": at(13, 0, 0),  # very start of the day after the range
    }
    for code, starts_at in starts.items():
        db.events.insert_one(make_event(code, timedelta(0), starts_at=starts_at))

    response = client.get(
        "/api/events/search",
        params={
            "date_from": at(10, 12).date().isoformat(),
            "date_to": at(12, 12).date().isoformat(),
        },
        headers=user_headers,
    )

    assert [event["code"] for event in response.json()] == ["FIRST", "LAST"]


@pytest.mark.parametrize(
    "param, day_offset, expected_codes",
    [
        ("date_from", 11, ["EVT002", "EVT003"]),
        ("date_to", 17, ["EVT001", "EVT002"]),
    ],
)
def test_date_search_works_with_only_one_bound(
    client, db, user_headers, param, day_offset, expected_codes
):
    for code, days in [("EVT001", 10), ("EVT002", 15), ("EVT003", 20)]:
        db.events.insert_one(
            make_event(code, timedelta(0), starts_at=at(days, 12))
        )

    response = client.get(
        "/api/events/search",
        params={param: at(day_offset, 12).date().isoformat()},
        headers=user_headers,
    )

    assert [event["code"] for event in response.json()] == expected_codes

Run pytest. You should see 45 passed.

Prove they can fail

Do these two experiments one at a time, and undo each before the next. Both change event_service.py.

Experiment 1: the last day. Change _start_of_day(date_to + timedelta(days=1)) to _start_of_day(date_to). Run pytest. The edge test must fail, because LAST (late on the last day) is now left out. Then:

powershell
git restore app\services\event_service.py

Experiment 2: the day after. In _bounds, change "$lte" if upper_inclusive else "$lt" to just "$lte". Run pytest. The edge test must fail, because AFTER (exactly midnight, the start of the next day) is now let in. Then:

powershell
git restore app\services\event_service.py
pytest

You must be back to 45 passed.

powershell
git add .
git commit -m "test: lock in date range edge days and single bounds" -m "Characterization tests: they pass immediately because the date filter already includes the whole first and last day and excludes the minute before and the moment after. Verified they can fail by temporarily dropping the next-day logic and by making the upper bound inclusive, then reverting. Used an AI assistant to write the tests." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The edge test has four events placed one minute either side of each boundary: the last minute before the range, the first moment of the range, the last minute of the range and the first moment after it. Range bugs hide at the edges, so that's where I test."
"Price and date ranges share _bounds, and the only difference is passed in: whether the upper limit is included. The helper has a name, a docstring and two tests per rule behind it."
"I broke the code in two different ways and watched the same test fail each time. Each experiment matches one specific mistake a developer could make."
What's next: search and past events

You haven't answered my question about past events in search, so I'll go with my plan. Search shows upcoming events only, as the list does. The next cycle is a Red test: a past event must not appear in search results. If you'd rather have past events in search, tell me now and I'll skip it.

Say "next" when you see 45 passed again.

next

Before this step, check that pytest shows 45 passed after the last revert. Then continue.

Step 40: RED, search must not show past events

I went with my plan: search shows upcoming events only, like the list. The test stores a past event and an upcoming one that both match the search text, so the only difference between them is the date.

Add this to the end of backend\tests\test_events_search.py:

python
def test_search_does_not_return_past_events(client, db, user_headers):
    db.events.insert_one(make_event("PAST01", timedelta(days=-1)))
    db.events.insert_one(make_event("NEXT01", timedelta(days=30)))

    response = client.get(
        "/api/events/search", params={"name": "rock"}, headers=user_headers
    )

    assert response.status_code == 200
    assert [event["code"] for event in response.json()] == ["NEXT01"]

Both events use the default name Rock Night, so both match the search text. A search that only filters by name returns both.

Run:

powershell
pytest

You should see 1 failed, 45 passed, with:

assert ['PAST01', 'NEXT01'] == ['NEXT01']

That is the correct red. Search has no idea that an event already happened.

Commit and push:

powershell
git add .
git commit -m "test: add failing test that search does not return past events" -m "RED: GET /api/events/search should only return events that have not started yet, like the event list. It fails because a past event that matches the search text is returned. Decision: a booking site should not show events nobody can book. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The assignment says the list shows upcoming events, and search is another way to find events to book. Showing past events there would be confusing, so I made both behave the same. I raised it as a decision instead of assuming."
"The two events match the search text equally. That way the test fails only because of the date, and passes only if the date rule is applied."
"One consequence I accept: a date range entirely in the past returns nothing. That is consistent with 'upcoming only', and I'll mention it in the README."

Run pytest, confirm 1 failed, 45 passed with ['PAST01', 'NEXT01'] == ['NEXT01'], and say "next" for Step 40 GREEN. It is a small change in search_events, and the refactor after it will remove the "upcoming" filter that the list and search would otherwise repeat.

next

Step 40: GREEN, search shows upcoming events only

We write only what the test needs. Search already builds a condition on starts_at for the date range. MongoDB allows several operators on one field and requires all of them to hold. So we add "after now" to that same condition, and the date range and the upcoming rule work together.

In backend\app\services\event_service.py, replace only the search_events function:

python
def search_events(
    db: Database,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> list[EventResponse]:
    """Return upcoming events matching the search, soonest first."""
    query: dict = {}
    if name:
        query["name"] = _contains_text(name)
    if venue:
        query["venue"] = _contains_text(venue)
    if category:
        query["category"] = _equals_text(category)

    price = _bounds(min_price, max_price)
    if price:
        query["ticket_price"] = price

    starts = _bounds(
        _start_of_day(date_from) if date_from is not None else None,
        # Everything before the start of the next day, so the last day is included.
        _start_of_day(date_to + timedelta(days=1)) if date_to is not None else None,
        upper_inclusive=False,
    )
    # Search shows upcoming events only, like the list. This sits on the same
    # field as the date range, and MongoDB requires every condition to hold.
    starts["$gt"] = datetime.now(timezone.utc)
    query["starts_at"] = starts

    return _find_events(db, query)

The changes are the new starts["$gt"] line, query["starts_at"] = starts which no longer sits inside an if, and the docstring.

Run:

powershell
pytest

You should see 46 passed. The date range tests still pass, because their events are all in the future.

Commit and push:

powershell
git add .
git commit -m "feat: search returns upcoming events only" -m "GREEN: search_events now adds 'starts after now' to the start time condition, together with any date range, so past events never appear in search results. The same rule is still written separately in list_events and will be shared in the refactor step. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Both the date range and the upcoming rule are conditions on starts_at, so I put them in one condition. MongoDB needs all of them to be true. If a user searches from a date in the past, the 'after now' rule still wins, because both must hold."
"The rule is in the database query, not a Python filter after it, like the other search filters."
"The commit message admits the list still has its own copy of the rule. I fix that in the refactor, with the tests as a safety net."

Run pytest, and when you see 46 passed, say "next". The Refactor step gives the "upcoming" rule one name, used by both the list and search. After that, the last piece of event reading is done and we continue with update and delete for admins, starting with a failing test that a normal user gets a 403 when updating an event.

next

Step 40: REFACTOR, one home for the "upcoming" rule

The rule "only events that haven't started" is now written in two places. list_events builds its own condition, and search_events adds starts["$gt"] by hand. We give it one home, so every future event query that should show only upcoming events gets the rule from one function. _find_events has only two callers, and both want upcoming events, so we replace it with _find_upcoming_events, which adds the rule itself.

Replace backend\app\services\event_service.py:

python
import re
from datetime import date, datetime, time, timedelta, timezone

from pymongo import ASCENDING
from pymongo.database import Database

from app.database import insert_unique
from app.errors import EventCodeAlreadyExistsError
from app.schemas import EventCreate, EventResponse


def create_event(db: Database, data: EventCreate) -> EventResponse:
    """Save a new event and return it with its generated id."""
    if db.events.find_one({"code": data.code}):
        raise EventCodeAlreadyExistsError()

    document = data.model_dump()
    insert_unique(db.events, document, EventCodeAlreadyExistsError)
    return to_event_response(document)


def list_events(db: Database) -> list[EventResponse]:
    """Return the events that have not started yet, soonest first."""
    return _find_upcoming_events(db, {})


def search_events(
    db: Database,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> list[EventResponse]:
    """Return upcoming events matching the search, soonest first."""
    query: dict = {}
    if name:
        query["name"] = _contains_text(name)
    if venue:
        query["venue"] = _contains_text(venue)
    if category:
        query["category"] = _equals_text(category)

    price = _bounds(min_price, max_price)
    if price:
        query["ticket_price"] = price

    starts = _bounds(
        _start_of_day(date_from) if date_from is not None else None,
        # Everything before the start of the next day, so the last day is included.
        _start_of_day(date_to + timedelta(days=1)) if date_to is not None else None,
        upper_inclusive=False,
    )
    if starts:
        query["starts_at"] = starts

    return _find_upcoming_events(db, query)


def to_event_response(event: dict) -> EventResponse:
    """Turn a stored event document into the details we send out."""
    return EventResponse(
        id=str(event["_id"]),
        code=event["code"],
        name=event["name"],
        venue=event["venue"],
        category=event["category"],
        starts_at=event["starts_at"],
        ticket_price=event["ticket_price"],
        seats_available=event["seats_available"],
    )


def _contains_text(text: str) -> dict:
    """Filter for 'contains this text', ignoring capital letters."""
    # re.escape makes the text match literally, so characters like "." or "("
    # typed by a user can't change the meaning of the search.
    return {"$regex": re.escape(text), "$options": "i"}


def _equals_text(text: str) -> dict:
    """Filter for 'is exactly this text', ignoring capital letters."""
    # The anchors ^ and $ make the whole value match, not just a part of it.
    return {"$regex": f"^{re.escape(text)}$", "$options": "i"}


def _bounds(lower=None, upper=None, upper_inclusive: bool = True) -> dict:
    """Filter for 'from lower to upper'. A missing bound is simply left out."""
    bounds: dict = {}
    if lower is not None:  # "is not None" so a bound of 0 still counts.
        bounds["$gte"] = lower
    if upper is not None:
        bounds["$lte" if upper_inclusive else "$lt"] = upper
    return bounds


def _start_of_day(day: date) -> datetime:
    """The first moment of the given day, in UTC."""
    return datetime.combine(day, time.min, tzinfo=timezone.utc)


def _find_upcoming_events(db: Database, query: dict) -> list[EventResponse]:
    """Run a query, keep only events that have not started, soonest first."""
    # This sits on the same field as any date range in the query, and
    # MongoDB requires every condition on a field to hold.
    starts = {**query.get("starts_at", {}), "$gt": datetime.now(timezone.utc)}
    cursor = db.events.find({**query, "starts_at": starts}).sort(
        "starts_at", ASCENDING
    )
    return [to_event_response(event) for event in cursor]

Don't touch the tests. Run:

powershell
pytest

You must still see 46 passed.

powershell
git add .
git commit -m "refactor: apply the upcoming-events rule in one place" -m "REFACTOR: list and search both needed 'only events that have not started', so _find_upcoming_events now adds that rule to any query and replaces _find_events. Behavior is unchanged and all tests still pass, including the past-event tests for both list and search. Used an AI assistant to suggest the helper." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview: "A business rule should live in one place. If 'upcoming' changes, say we start allowing booking until an hour after the start, I edit one function, and the tests for both the list and the search tell me if anything breaks."

Reading events is now done. Next are the admin-only actions, update and delete.

Step 41: RED, normal users can't update an event

The assignment has PUT /api/events/:id as an admin-only route. As with creating, we start with the permission rule. The test uses an event that really exists, so the 403 can only come from the role and not from a missing event.

Create backend\tests\test_events_update.py:

python
from datetime import timedelta

from tests.helpers import make_event


def test_normal_user_cannot_update_an_event(
    client, db, user_headers, event_payload
):
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id

    response = client.put(
        f"/api/events/{event_id}", json=event_payload, headers=user_headers
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"

Run:

powershell
pytest

You should see 1 failed, 46 passed, with assert 404 == 403. The route /api/events/{id} doesn't exist yet, so FastAPI answers 404. That is the correct red.

powershell
git add .
git commit -m "test: add failing test that normal users cannot update events" -m "RED: a logged-in user with the role 'user' calling PUT /api/events/{id} on an existing event should get 403 with the message 'Admin access required'. It fails with 404 because the update route does not exist yet. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Like creating an event, I start with the permission rule. The event in the test really exists, so the 403 can only be about the role."
"The admin guard runs before the route looks for the event. So a normal user gets a 403 even for an id that doesn't exist, and can't use the API to find out which ids are real."
"I'm sending a full, valid event body, so a validation error can't hide a missing permission check."

Run pytest, confirm 1 failed, 46 passed with 404 == 403, and say "next" for Step 41 GREEN. It adds the route with the same fail-closed admin guard we used for create.

next

Step 41: GREEN, add the update route with the admin guard

We follow the plan from the create route. The route exists and requires an admin, and it doesn't change anything yet. Admins actually updating an event comes from the next failing tests.

Add this route to the end of backend\app\routers\events.py. No new imports are needed:

python
@router.put(
    "/events/{event_id}",
    dependencies=[Depends(require_admin)],
)
def update_event(event_id: str, event: EventCreate):
    """Update an event. Admin only. Saving the changes is not built yet."""
    return {}

The route takes the same body as creating an event (EventCreate). That matches PUT, which means "replace this event with this new version".

Run:

powershell
pytest

You should see 47 passed.

Commit and push:

powershell
git add .
git commit -m "feat: add admin-only update route for events" -m "GREEN: PUT /api/events/{id} now exists and depends on require_admin, so normal users get 403 'Admin access required'. The route does not change anything yet, because admins actually updating an event will be driven by the next tests. Used an AI assistant to write the route." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The route reuses require_admin, so the permission rule has the same tested code as creating an event. The check runs before my route code, so a normal user can never reach the update logic."
"It returns an empty placeholder, and the commit message says so. This commit is only about the guard, and the real behavior comes from later failing tests."
"PUT means 'replace the whole event', so it takes the same body as create, with every field required. A partial update would be PATCH, and the assignment asks for PUT."

Two problems are coming, and I'm telling you now so they don't surprise you. Both get a failing test first:

A badly formed id. MongoDB ids are 24-character hex strings. An id like abc will crash the server with a 500, and it should be a clean error.
The unique code rule on update. An admin changing an event's code to one that another event uses must get the same 409, and an event keeping its own code must not conflict with itself.

Run pytest, and when you see 47 passed, say "next". The Refactor step is a quick look, and then the Red test is an admin updating an event: the response must show the new details and the database must hold them.

next

Step 41: REFACTOR, nothing needed

The route from this cycle is a short placeholder with the admin guard, and the test is small. There is nothing to clean up, so there is no refactor commit. Make sure your Green commit is pushed.

Step 42: RED, an admin can update an event

Now the real behavior. An admin sends a new version of an event, and the response must show the new details. The test also checks that the new details are really saved, because a response alone can hide a bug where nothing was written.

The event in the test keeps its own code (EVT001). Changing a code to one that another event uses is a separate rule, and it gets its own test later.

Add this to the end of backend\tests\test_events_update.py:

python
def test_admin_can_update_an_event(client, db, admin_headers, event_payload):
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id
    changes = {
        **event_payload,
        "name": "Jazz Night",
        "venue": "Lake Hall",
        "ticket_price": 650.0,
        "seats_available": 80,
    }

    response = client.put(
        f"/api/events/{event_id}", json=changes, headers=admin_headers
    )

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == str(event_id)
    assert body["name"] == "Jazz Night"
    assert body["venue"] == "Lake Hall"
    assert body["ticket_price"] == 650.0
    assert body["seats_available"] == 80

    stored = db.events.find_one({"_id": event_id})
    assert stored["name"] == "Jazz Night"
    assert stored["venue"] == "Lake Hall"
    assert stored["ticket_price"] == 650.0
    assert stored["seats_available"] == 80

Run:

powershell
pytest

You should see 1 failed, 47 passed. The status code check passes, because the placeholder route already answers 200. The test then fails on the next line with:

KeyError: 'id'

The placeholder returns an empty {}. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test that an admin can update an event" -m "RED: PUT /api/events/{id} as an admin should return the updated event and save the new details in the database. It fails because the route currently returns an empty body and changes nothing. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The test checks two things: what the API says (the response body) and what the API did (the stored document), as I did for creating an event."
"The failure is KeyError: 'id', not a status code mismatch. The placeholder already returned 200, so the test fails at the first thing that really matters: the body."
"I change four fields at once, so a half-done update that only saves the name would still fail."
"PUT means 'replace the event with this version', so the test sends every field, as the assignment's route requires."

Run pytest, confirm 1 failed, 47 passed with KeyError: 'id', and say "next" for Step 42 GREEN. It adds an update_event service function and connects the route to it.

next

Step 42: GREEN, save the update and return it

We write only what the test needs: a service function that replaces the event's fields and returns the new version, and a route that calls it. The cases of an id that doesn't exist, an id that is badly formed and a code that another event already uses are not handled yet. Each of them gets its own failing test.

1. In backend\app\services\event_service.py, change the imports at the top so they include these two lines:

python
from bson import ObjectId
from pymongo import ASCENDING, ReturnDocument

The second one replaces the old from pymongo import ASCENDING line.

Then add this function right after create_event:

python
def update_event(db: Database, event_id: str, data: EventCreate) -> EventResponse:
    """Replace an event's details and return the updated event."""
    updated = db.events.find_one_and_update(
        {"_id": ObjectId(event_id)},
        {"$set": data.model_dump()},
        return_document=ReturnDocument.AFTER,
    )
    return to_event_response(updated)

2. In backend\app\routers\events.py, replace only the update_event route:

python
@router.put(
    "/events/{event_id}",
    response_model=EventResponse,
    dependencies=[Depends(require_admin)],
)
def update_event(
    event_id: str, event: EventCreate, db: Database = Depends(get_db)
):
    """Update an event. Admin only."""
    return event_service.update_event(db, event_id, event)

Run:

powershell
pytest

You should see 48 passed.

Commit and push:

powershell
git add .
git commit -m "feat: let an admin update an event" -m "GREEN: PUT /api/events/{id} now replaces the event's details in MongoDB and returns the updated event. An id that does not exist, an id that is badly formed and a code that another event already uses are not handled yet and will be driven by the next tests. Used an AI assistant to write the service function and route." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"find_one_and_update changes the event and hands back the new version in one database operation, so I don't need a second read. ReturnDocument.AFTER means 'give me the document as it is after the change', and without it MongoDB returns the old one."
"$set writes the fields I send and leaves other fields untouched. This matters later: if I add fields that an admin doesn't send, the update won't wipe them."
"The response goes through the same mapper as create and list, so every event route returns the same shape."
"The commit message lists what is missing. Right now, an id that doesn't exist crashes with a 500, and I'm fixing that with a failing test next."

Run pytest, and when you see 48 passed, say "next". The Refactor step is a quick look. After that, the Red test is an admin updating an event that doesn't exist, which should return a clean 404 Event not found.

next

Step 42: REFACTOR, nothing needed

update_event is one database call and one mapper call, and the route is thin. The conversion ObjectId(event_id) will soon be needed in delete and booking too, but it appears only once so far, so a helper now would be a guess. We'll extract it when the second copy shows up. There is no refactor commit this time. Make sure your Green commit is pushed.

Step 43: RED, updating an event that doesn't exist

Right now the service gets None back from MongoDB when no event has that id, and then crashes while building the response. The user would see a 500 for what is really "that event isn't there". We want a clean 404 Event not found.

The test uses a well-formed id that nobody owns. A badly formed id like abc is a different problem and gets its own test later.

Add this import at the top of backend\tests\test_events_update.py:

python
from bson import ObjectId

Then add this to the end of the file:

python
def test_updating_a_missing_event_returns_404(client, admin_headers, event_payload):
    missing_id = ObjectId()  # a valid id that no event has

    response = client.put(
        f"/api/events/{missing_id}", json=event_payload, headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"

Run:

powershell
pytest

You should see 1 failed, 48 passed. The failure is a crash, not an assert line:

TypeError: 'NoneType' object is not subscriptable

That is the correct red. It is the same kind of failure as the unknown email at login: the bug is a crash, and the test client shows it directly. A real user would get a 500.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for updating an event that does not exist" -m "RED: PUT /api/events/{id} with a well-formed id that no event has should return 404 with the message 'Event not found'. It fails because the service crashes when MongoDB finds nothing to update. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"404 means 'that thing isn't there', and it's the caller's mistake, not a server bug, so it must not be a 500."
"I generate a real, well-formed id with ObjectId(). It's guaranteed not to exist, and it keeps this test about one thing: a missing event. A malformed id is a separate case, and I'll test it separately."
"The test sends a valid body and an admin token, so the 404 can only come from the missing event."
"The same 'Event not found' error will be reused when I build delete and booking, so I'll put it in the central error handling, as I did for the other business errors."

Run pytest, confirm 1 failed, 48 passed with the TypeError, and say "next" for Step 43 GREEN. It adds an EventNotFoundError and maps it to a 404 in the central handler.

next

Adding a not-found error and wiring it into the update path.
Step 43: GREEN, return 404 for a missing event

The fix follows the same pattern as every other business error: one error class, one line in the status table, and one check in the service.

1. Add this to the end of backend\app\errors.py:

python
class EventNotFoundError(DomainError):
    """Raised when an event is asked for by an id that no event has."""

    message = "Event not found"

2. Replace backend\app\error_handlers.py:

python
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.errors import (
    AdminRequiredError,
    DomainError,
    EmailAlreadyRegisteredError,
    EventCodeAlreadyExistsError,
    EventNotFoundError,
    InvalidCredentialsError,
    NotAuthenticatedError,
)

# Which HTTP status each business error should produce.
STATUS_BY_ERROR: dict[type[DomainError], int] = {
    EmailAlreadyRegisteredError: status.HTTP_409_CONFLICT,
    EventCodeAlreadyExistsError: status.HTTP_409_CONFLICT,
    EventNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidCredentialsError: status.HTTP_401_UNAUTHORIZED,
    NotAuthenticatedError: status.HTTP_401_UNAUTHORIZED,
    AdminRequiredError: status.HTTP_403_FORBIDDEN,
}


def register_error_handlers(application: FastAPI) -> None:
    """Turn business errors raised anywhere in the app into clean JSON responses."""

    @application.exception_handler(DomainError)
    async def handle_domain_error(request: Request, error: DomainError):
        code = STATUS_BY_ERROR.get(type(error), status.HTTP_400_BAD_REQUEST)
        return JSONResponse(status_code=code, content={"detail": error.message})

3. In backend\app\services\event_service.py, change the errors import line to:

python
from app.errors import EventCodeAlreadyExistsError, EventNotFoundError

Then replace only the update_event function:

python
def update_event(db: Database, event_id: str, data: EventCreate) -> EventResponse:
    """Replace an event's details and return the updated event."""
    updated = db.events.find_one_and_update(
        {"_id": ObjectId(event_id)},
        {"$set": data.model_dump()},
        return_document=ReturnDocument.AFTER,
    )
    if updated is None:
        raise EventNotFoundError()
    return to_event_response(updated)

Run:

powershell
pytest

You should see 49 passed.

Commit and push:

powershell
git add .
git commit -m "feat: return 404 when updating an event that does not exist" -m "GREEN: update_event raises EventNotFoundError when MongoDB finds no event with that id, and the central handler turns it into a 404 'Event not found'. A badly formed id and a code that another event already uses are not handled yet. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"find_one_and_update returns None when nothing matched, so one check tells me the event is missing. I don't need a separate 'does it exist?' query first, which also avoids a race where the event is deleted between the check and the update."
"Adding the rule took one error class, one line in the status table and one if. No route changed. That is the payoff of the central handler."
"I reused the same style of message as my other errors, short and clear, so the frontend can show detail for every failure the same way."

Run pytest, and when you see 49 passed, say "next". The Refactor step is a quick look. After that, the Red test is the problem I warned you about: a badly formed id like abc. Right now that crashes inside ObjectId(...), and it should be a clean 404 as well.

next

Step 43: REFACTOR, nothing needed

The change from this cycle was one error class, one line in the status table and one if. The next test will need ObjectId(event_id) handled in a second place, so I'll extract a helper then, once the repetition is real. There is no refactor commit this time. Make sure your Green commit is pushed.

Step 44: RED, a badly formed id

A MongoDB id is a 24-character hex string. If someone sends abc, ObjectId("abc") raises an error, so the server crashes and a real user would get a 500. No event can have an id like that, so the honest answer is the same as for a missing event: 404 Event not found.

Add this to the end of backend\tests\test_events_update.py:

python
def test_updating_with_a_malformed_id_returns_404(
    client, admin_headers, event_payload
):
    response = client.put(
        "/api/events/abc", json=event_payload, headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"

Run:

powershell
pytest

You should see 1 failed, 49 passed. The failure is a crash, like the missing event before it:

bson.errors.InvalidId: 'abc' is not a valid ObjectId, it must be a 12-byte input or a 24-character hex string

That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for updating an event with a malformed id" -m "RED: PUT /api/events/abc should return 404 with the message 'Event not found', because no event can have an id that is not a valid MongoDB id. It fails because ObjectId raises an error that nothing catches. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Anyone can type anything into a URL, so an id that is not a valid MongoDB id is a normal input from a client, and it must never crash the server."
"I chose 404 and not 422. The id can't belong to any event, so 'not found' is the truthful answer, and it is the same message the client gets for an id that looks valid but doesn't exist. They don't learn how ids are formatted."
"The admin check runs before the id is read, so this test uses an admin token. A normal user still gets a 403 first."
"This will matter for every route with an id: delete, booking and cancelling. So I'll fix it once, in one place, in the refactor step."

Run pytest, confirm 1 failed, 49 passed with InvalidId, and say "next" for Step 44 GREEN.

next

Step 44: GREEN, treat a malformed id as "not found"

The fix is in the service. We catch the error that ObjectId(...) raises for a bad id and raise the same EventNotFoundError we already use. The central handler already turns that into a 404, so the route and the handler don't change.

In backend\app\services\event_service.py, add this import at the top, next to the other bson import:

python
from bson.errors import InvalidId

Then replace only the update_event function:

python
def update_event(db: Database, event_id: str, data: EventCreate) -> EventResponse:
    """Replace an event's details and return the updated event."""
    try:
        object_id = ObjectId(event_id)
    except InvalidId as error:
        # No event can have an id like this, so it is simply "not found".
        raise EventNotFoundError() from error

    updated = db.events.find_one_and_update(
        {"_id": object_id},
        {"$set": data.model_dump()},
        return_document=ReturnDocument.AFTER,
    )
    if updated is None:
        raise EventNotFoundError()
    return to_event_response(updated)

Run:

powershell
pytest

You should see 50 passed.

Commit and push:

powershell
git add .
git commit -m "fix: return 404 when updating an event with a malformed id" -m "GREEN: update_event catches InvalidId from ObjectId and raises EventNotFoundError, so an id like 'abc' gets the same clean 404 'Event not found' as an id that no event has, instead of a crash. A code that another event already uses is not handled yet. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"A malformed id and a missing id give the same answer, so a client can't learn anything about how my ids are built."
"I reused EventNotFoundError, so the 404 came from the central handler with no new code."
"raise ... from error keeps the original error attached for debugging, but the client only sees Event not found."

Run pytest, and when you see 50 passed, say "next". The Refactor step has a small, real job: the try/except now hides what update_event is about. We'll move the id conversion into a helper with a clear name, and the upcoming delete route can reuse it. After that comes the Red test for the last update rule: changing an event's code to one that another event already uses must give the same 409 as creating a duplicate.

next

Step 44: REFACTOR, give the id check a name

update_event now starts with a try/except that has nothing to do with updating. The delete route and the booking routes will need the same conversion, so we move it into a helper with a clear name.

Replace backend\app\services\event_service.py:

python
import re
from datetime import date, datetime, time, timedelta, timezone

from bson import ObjectId
from bson.errors import InvalidId
from pymongo import ASCENDING, ReturnDocument
from pymongo.database import Database

from app.database import insert_unique
from app.errors import EventCodeAlreadyExistsError, EventNotFoundError
from app.schemas import EventCreate, EventResponse


def create_event(db: Database, data: EventCreate) -> EventResponse:
    """Save a new event and return it with its generated id."""
    if db.events.find_one({"code": data.code}):
        raise EventCodeAlreadyExistsError()

    document = data.model_dump()
    insert_unique(db.events, document, EventCodeAlreadyExistsError)
    return to_event_response(document)


def update_event(db: Database, event_id: str, data: EventCreate) -> EventResponse:
    """Replace an event's details and return the updated event."""
    updated = db.events.find_one_and_update(
        {"_id": _to_object_id(event_id)},
        {"$set": data.model_dump()},
        return_document=ReturnDocument.AFTER,
    )
    if updated is None:
        raise EventNotFoundError()
    return to_event_response(updated)


def list_events(db: Database) -> list[EventResponse]:
    """Return the events that have not started yet, soonest first."""
    return _find_upcoming_events(db, {})


def search_events(
    db: Database,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> list[EventResponse]:
    """Return upcoming events matching the search, soonest first."""
    query: dict = {}
    if name:
        query["name"] = _contains_text(name)
    if venue:
        query["venue"] = _contains_text(venue)
    if category:
        query["category"] = _equals_text(category)

    price = _bounds(min_price, max_price)
    if price:
        query["ticket_price"] = price

    starts = _bounds(
        _start_of_day(date_from) if date_from is not None else None,
        # Everything before the start of the next day, so the last day is included.
        _start_of_day(date_to + timedelta(days=1)) if date_to is not None else None,
        upper_inclusive=False,
    )
    if starts:
        query["starts_at"] = starts

    return _find_upcoming_events(db, query)


def to_event_response(event: dict) -> EventResponse:
    """Turn a stored event document into the details we send out."""
    return EventResponse(
        id=str(event["_id"]),
        code=event["code"],
        name=event["name"],
        venue=event["venue"],
        category=event["category"],
        starts_at=event["starts_at"],
        ticket_price=event["ticket_price"],
        seats_available=event["seats_available"],
    )


def _to_object_id(event_id: str) -> ObjectId:
    """Turn the id from a URL into a MongoDB id. A malformed id means 'not found'."""
    try:
        return ObjectId(event_id)
    except InvalidId as error:
        # No event can have an id like this.
        raise EventNotFoundError() from error


def _contains_text(text: str) -> dict:
    """Filter for 'contains this text', ignoring capital letters."""
    # re.escape makes the text match literally, so characters like "." or "("
    # typed by a user can't change the meaning of the search.
    return {"$regex": re.escape(text), "$options": "i"}


def _equals_text(text: str) -> dict:
    """Filter for 'is exactly this text', ignoring capital letters."""
    # The anchors ^ and $ make the whole value match, not just a part of it.
    return {"$regex": f"^{re.escape(text)}$", "$options": "i"}


def _bounds(lower=None, upper=None, upper_inclusive: bool = True) -> dict:
    """Filter for 'from lower to upper'. A missing bound is simply left out."""
    bounds: dict = {}
    if lower is not None:  # "is not None" so a bound of 0 still counts.
        bounds["$gte"] = lower
    if upper is not None:
        bounds["$lte" if upper_inclusive else "$lt"] = upper
    return bounds


def _start_of_day(day: date) -> datetime:
    """The first moment of the given day, in UTC."""
    return datetime.combine(day, time.min, tzinfo=timezone.utc)


def _find_upcoming_events(db: Database, query: dict) -> list[EventResponse]:
    """Run a query, keep only events that have not started, soonest first."""
    # This sits on the same field as any date range in the query, and
    # MongoDB requires every condition on a field to hold.
    starts = {**query.get("starts_at", {}), "$gt": datetime.now(timezone.utc)}
    cursor = db.events.find({**query, "starts_at": starts}).sort(
        "starts_at", ASCENDING
    )
    return [to_event_response(event) for event in cursor]

Don't touch the tests. Run:

powershell
pytest

You must still see 50 passed.

powershell
git add .
git commit -m "refactor: move id conversion into a named helper" -m "REFACTOR: update_event started with a try/except unrelated to updating, so the conversion of a URL id into a MongoDB id now lives in _to_object_id, ready to be reused by delete and booking. Behavior is unchanged and all tests still pass. Used an AI assistant to suggest the helper." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview: "I waited until the id handling grew into its own concern, then gave it a name. update_event reads as one job again, and every future route with an id gets the same 'malformed means not found' rule from one place."

Step 45: RED, updating to a code another event uses

The unique event code rule must also hold on update. An admin who changes event 2's code to event 1's code must get the same 409 Event code already exists, and event 2 must keep its old code.

Add this to the end of backend\tests\test_events_update.py:

python
def test_updating_to_a_code_another_event_uses_returns_409(
    client, db, admin_headers, event_payload
):
    db.events.insert_one(make_event("EVT001", timedelta(days=10)))
    second_id = db.events.insert_one(make_event("EVT002", timedelta(days=20))).inserted_id

    response = client.put(
        f"/api/events/{second_id}",
        json={**event_payload, "code": "EVT001"},
        headers=admin_headers,
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"
    assert db.events.find_one({"_id": second_id})["code"] == "EVT002"

Run:

powershell
pytest

You should see 1 failed, 50 passed, with assert 200 == 409. The update goes through and two events now share a code. The test doesn't create the unique index on purpose. The service check is what we're driving here, and the index layer comes afterwards, as it did for create.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for updating an event to an existing code" -m "RED: changing an event's code to one that another event already uses should return 409 'Event code already exists' and leave the event with its old code. It fails because the update goes through and two events end up sharing a code. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The unique code rule from the assignment says that adding or updating an event with an existing code must be rejected. Creating was covered earlier, and this test covers updating."
"The test also checks that the second event kept its old code. A rejected update must leave the data unchanged."
"There's a trap in the next step. An event must be allowed to keep its own code when an admin changes only the venue. A naive check, 'does any event have this code?', would reject every update. My earlier test test_admin_can_update_an_event already does exactly that, so it will catch the mistake."

Run pytest, confirm 1 failed, 50 passed with 200 == 409, and say "next" for Step 45 GREEN.

next

Step 45: GREEN, reject a code that another event uses

The update now looks for a different event with the same code before it writes anything. $ne means "not equal", so an event is never compared with itself. That avoids the trap from last time: an admin who changes only the venue keeps the event's own code, and the update still goes through.

In backend\app\services\event_service.py, replace only the update_event function:

python
def update_event(db: Database, event_id: str, data: EventCreate) -> EventResponse:
    """Replace an event's details and return the updated event."""
    object_id = _to_object_id(event_id)

    # Another event with this code? The event being updated doesn't count.
    if db.events.find_one({"code": data.code, "_id": {"$ne": object_id}}):
        raise EventCodeAlreadyExistsError()

    updated = db.events.find_one_and_update(
        {"_id": object_id},
        {"$set": data.model_dump()},
        return_document=ReturnDocument.AFTER,
    )
    if updated is None:
        raise EventNotFoundError()
    return to_event_response(updated)

Run:

powershell
pytest

You should see 51 passed. The earlier test where an admin updates an event and keeps its code still passes, which proves the check doesn't block an event from keeping its own code.

Commit and push:

powershell
git add .
git commit -m "feat: reject updating an event to a code another event uses" -m "GREEN: update_event looks for a different event with the same code and raises EventCodeAlreadyExistsError, which the central handler turns into a 409. An event may keep its own code. Two requests at the same moment can still slip through, so a test for the unique index on updates will follow. Used an AI assistant to write the check." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The check asks 'does a different event have this code?'. Without the $ne part, every update would conflict with the event itself, because the event already has that code."
"My earlier update test, where the admin keeps the code, would have failed if I had written the check naively. Existing tests protect new rules from breaking old behavior."
"I reused EventCodeAlreadyExistsError, so the 409 came from the central handler with no new code."
"A small honest detail: if an admin updates a missing event with a code that another event uses, they get the 409 before the 404. It's an edge case, and both answers are true. I could reorder it, but I wouldn't spend effort on it unless a requirement asked."
"Like the other duplicate rules, this check has a race condition, and the unique index is already in the database. The update path doesn't turn MongoDB's duplicate error into a clean 409 yet, and that gets its own failing test next."

Run pytest, and when you see 51 passed, say "next". The Refactor step is a quick look. After that comes the Red test for the race: two admins changing codes at the same moment, simulated by making the code check blind, like we did for create. It will fail with a 500 until the service catches MongoDB's duplicate error.

next

Step 45: REFACTOR, one helper for the code check

create_event and update_event both ask "is this event code already taken?". The only difference is that the update must ignore the event being updated. We give that question one name.

In backend\app\services\event_service.py, replace create_event and update_event with these two:

python
def create_event(db: Database, data: EventCreate) -> EventResponse:
    """Save a new event and return it with its generated id."""
    if _code_is_taken(db, data.code):
        raise EventCodeAlreadyExistsError()

    document = data.model_dump()
    insert_unique(db.events, document, EventCodeAlreadyExistsError)
    return to_event_response(document)


def update_event(db: Database, event_id: str, data: EventCreate) -> EventResponse:
    """Replace an event's details and return the updated event."""
    object_id = _to_object_id(event_id)

    if _code_is_taken(db, data.code, ignoring=object_id):
        raise EventCodeAlreadyExistsError()

    updated = db.events.find_one_and_update(
        {"_id": object_id},
        {"$set": data.model_dump()},
        return_document=ReturnDocument.AFTER,
    )
    if updated is None:
        raise EventNotFoundError()
    return to_event_response(updated)

Then add this helper next to the other private helpers, for example right after _to_object_id:

python
def _code_is_taken(
    db: Database, code: str, ignoring: ObjectId | None = None
) -> bool:
    """Quick friendly check. The unique index is the final guard."""
    query: dict = {"code": code}
    if ignoring is not None:
        # An event never conflicts with its own code.
        query["_id"] = {"$ne": ignoring}
    return db.events.find_one(query) is not None

Don't touch the tests. Run:

powershell
pytest

You must still see 51 passed.

powershell
git add .
git commit -m "refactor: share one event code check between create and update" -m "REFACTOR: create and update both asked whether an event code is already used, so that now lives in _code_is_taken, with an option to ignore the event being updated. Behavior is unchanged and all tests still pass. Used an AI assistant to suggest the helper." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview: "The two checks differed by one condition, so I made that condition an optional argument. The name says what it asks, and the comment says the unique index is the real guard."

Step 46: RED, a duplicate code that slips past the update check

This is the race condition test for update. The service check can be beaten by two admins at the same moment. As in the create test, the "does this code exist?" check is made blind only for the events collection, so the admin login still works. The unique index is real and is the only thing left to stop the duplicate.

Add these imports at the top of backend\tests\test_events_update.py:

python
from unittest.mock import patch

from fastapi.testclient import TestClient
from pymongo.collection import Collection

from app.database import ensure_indexes
from app.main import app

Then add this test to the end of the file:

python
def test_duplicate_code_slipping_past_the_update_check_returns_409(
    client, db, admin_headers, event_payload
):
    ensure_indexes(db)
    db.events.insert_one(make_event("EVT001", timedelta(days=10)))
    second_id = db.events.insert_one(make_event("EVT002", timedelta(days=20))).inserted_id
    # Return real HTTP responses instead of raising crashes inside the test.
    lenient_client = TestClient(app, raise_server_exceptions=False)

    real_find_one = Collection.find_one

    def find_one_blind_to_events(self, *args, **kwargs):
        """Simulate the race: the event code check finds nothing."""
        if self.name == "events":
            return None
        return real_find_one(self, *args, **kwargs)

    with patch.object(Collection, "find_one", find_one_blind_to_events):
        response = lenient_client.put(
            f"/api/events/{second_id}",
            json={**event_payload, "code": "EVT001"},
            headers=admin_headers,
        )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"
    assert db.events.find_one({"_id": second_id})["code"] == "EVT002"

Run:

powershell
pytest

You should see 1 failed, 51 passed, with assert 500 == 409. The unique index correctly blocks the duplicate, but the service doesn't catch MongoDB's DuplicateKeyError on update, so the user would get a generic server error. That is the correct red.

powershell
git add .
git commit -m "test: add failing test for the event code race condition on update" -m "RED: if two requests pass the event code check at the same moment while updating, the unique index blocks the second write and the API should still answer 409 Event code already exists, leaving the event with its old code. It fails with a 500 because DuplicateKeyError is not handled on update. The race is simulated by making the existence check blind to the events collection only. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"I already protect updates with a quick check, but a check followed by a write can be beaten by two simultaneous requests. The unique index in the database stops the second one, and this test proves the user then gets a clean 409 and not a 500."
"The test also checks that the event kept its old code. A rejected update must leave the data unchanged."
"I used the same technique as the create race test: the fake only blinds the events collection, so the admin login works and the test fails only for the reason in its name."

One cleanup I'm noting for later: the "blind find_one" helper is now written in two test files. When the green step is done, we'll move it into conftest.py.

Run pytest, confirm 1 failed, 51 passed with 500 == 409, and say "next" for Step 46 GREEN.

next

Step 46: GREEN, turn the database's duplicate error into a 409 on update

The fix is the same as for create: catch MongoDB's DuplicateKeyError around the write and raise our own business error. The central handler already turns it into a 409, so the route and the handler don't change.

In backend\app\services\event_service.py, add this import at the top, with the other imports:

python
from pymongo.errors import DuplicateKeyError

Then replace only the update_event function:

python
def update_event(db: Database, event_id: str, data: EventCreate) -> EventResponse:
    """Replace an event's details and return the updated event."""
    object_id = _to_object_id(event_id)

    if _code_is_taken(db, data.code, ignoring=object_id):
        raise EventCodeAlreadyExistsError()

    try:
        updated = db.events.find_one_and_update(
            {"_id": object_id},
            {"$set": data.model_dump()},
            return_document=ReturnDocument.AFTER,
        )
    except DuplicateKeyError as error:
        # Another request took this code after our quick check.
        raise EventCodeAlreadyExistsError() from error

    if updated is None:
        raise EventNotFoundError()
    return to_event_response(updated)

The only new part is the try/except around the update.

Run:

powershell
pytest

You should see 52 passed.

Commit and push:

powershell
git add .
git commit -m "fix: return 409 when the database rejects a duplicate code on update" -m "GREEN: update_event catches DuplicateKeyError from the unique index and raises EventCodeAlreadyExistsError, so a race between two requests gives the same clean 409 instead of a 500. Used an AI assistant to write the error handling." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The update has the same two layers as create: a quick check that answers nearly every time, and the unique index as the final guard. Both end in the same error, so the client sees one 409 whichever layer caught it."
"The try/except sits only around the database write, so it can't hide unrelated errors."
"The event keeps its old code, because the database refused the whole write. The test checks that."

Run pytest, and when you see 52 passed, say "next". The Refactor step now has two jobs. The insert_unique helper from earlier does the same catch-and-convert for inserts, so we'll look at whether updates can share it. We'll also move the "blind find_one" test helper, which now exists in two test files, into conftest.py.

next

Step 46: REFACTOR, two cleanups

Cleanup 1: one place for "the database said no". insert_unique catches MongoDB's DuplicateKeyError for inserts, and update_event now has the same try/except for updates. We turn the catch into a small reusable block, and insert_unique uses it too.

Replace backend\app\database.py:

python
from contextlib import contextmanager

from pymongo import ASCENDING, MongoClient
from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.config import settings


def create_mongo_client() -> MongoClient:
    """Build the MongoDB client. tz_aware makes dates come back labelled as UTC."""
    return MongoClient(settings.mongodb_url, tz_aware=True)


client = create_mongo_client()


def get_db() -> Database:
    """Return the application database. Used as a FastAPI dependency."""
    return client[settings.database_name]


def ensure_indexes(db: Database) -> None:
    """Create the rules the database must enforce itself. Safe to run many times."""
    db.users.create_index([("email", ASCENDING)], unique=True)
    db.events.create_index([("code", ASCENDING)], unique=True)


@contextmanager
def unique_violation_as(error_class: type[Exception]):
    """Inside this block, a write refused by a unique index raises the given error."""
    try:
        yield
    except DuplicateKeyError as duplicate:
        raise error_class() from duplicate


def insert_unique(
    collection: Collection, document: dict, error_class: type[Exception]
) -> None:
    """Insert a document. If a unique index refuses it, raise the given error instead."""
    with unique_violation_as(error_class):
        collection.insert_one(document)  # MongoDB adds the "_id" to this dict.

In backend\app\services\event_service.py, change the database import line to:

python
from app.database import insert_unique, unique_violation_as

Delete the line from pymongo.errors import DuplicateKeyError, since the service doesn't use it any more. Then replace only the update_event function:

python
def update_event(db: Database, event_id: str, data: EventCreate) -> EventResponse:
    """Replace an event's details and return the updated event."""
    object_id = _to_object_id(event_id)

    if _code_is_taken(db, data.code, ignoring=object_id):
        raise EventCodeAlreadyExistsError()

    # If another request took this code after our quick check, the unique
    # index refuses the write and we raise a clean business error.
    with unique_violation_as(EventCodeAlreadyExistsError):
        updated = db.events.find_one_and_update(
            {"_id": object_id},
            {"$set": data.model_dump()},
            return_document=ReturnDocument.AFTER,
        )

    if updated is None:
        raise EventNotFoundError()
    return to_event_response(updated)

Cleanup 2: the "blind lookup" test helper. The fake that makes the code check find nothing is written out in two test files. We move it into backend\tests\helpers.py. It becomes a context manager and not a fixture, because the patch must be active only around the request. The tests' final checks read the events collection, and with the patch on they would find nothing.

Replace backend\tests\helpers.py:

python
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from pymongo.collection import Collection


def make_event(code: str, starts_in: timedelta, **overrides) -> dict:
    """A stored event document that starts the given time from now.

    Pass keyword arguments such as name="Jazz Night" to change any field.
    """
    event = {
        "code": code,
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "starts_at": datetime.now(timezone.utc) + starts_in,
        "ticket_price": 499.0,
        "seats_available": 100,
    }
    return {**event, **overrides}


@contextmanager
def event_code_check_blind():
    """Simulate a race: inside this block, looking up an event finds nothing.

    Only the events collection is affected, so logging in still works.
    """
    real_find_one = Collection.find_one

    def find_one_blind_to_events(self, *args, **kwargs):
        if self.name == "events":
            return None
        return real_find_one(self, *args, **kwargs)

    with patch.object(Collection, "find_one", find_one_blind_to_events):
        yield

Now update the two test files.

backend\tests\test_events_create.py: make the imports at the top exactly these (this drops patch and Collection):

python
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from app.database import ensure_indexes
from app.main import app
from tests.helpers import event_code_check_blind

Then replace only the test test_duplicate_event_code_slipping_past_the_check_returns_409:

python
def test_duplicate_event_code_slipping_past_the_check_returns_409(
    client, db, admin_headers, event_payload
):
    ensure_indexes(db)
    db.events.insert_one({"code": event_payload["code"]})
    # Return real HTTP responses instead of raising crashes inside the test.
    lenient_client = TestClient(app, raise_server_exceptions=False)

    with event_code_check_blind():
        response = lenient_client.post(
            "/api/events", json=event_payload, headers=admin_headers
        )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"
    assert db.events.count_documents({"code": event_payload["code"]}) == 1

backend\tests\test_events_update.py: make the imports at the top exactly these:

python
from datetime import timedelta

from bson import ObjectId
from fastapi.testclient import TestClient

from app.database import ensure_indexes
from app.main import app
from tests.helpers import event_code_check_blind, make_event

Then replace only the test test_duplicate_code_slipping_past_the_update_check_returns_409:

python
def test_duplicate_code_slipping_past_the_update_check_returns_409(
    client, db, admin_headers, event_payload
):
    ensure_indexes(db)
    db.events.insert_one(make_event("EVT001", timedelta(days=10)))
    second_id = db.events.insert_one(make_event("EVT002", timedelta(days=20))).inserted_id
    # Return real HTTP responses instead of raising crashes inside the test.
    lenient_client = TestClient(app, raise_server_exceptions=False)

    with event_code_check_blind():
        response = lenient_client.put(
            f"/api/events/{second_id}",
            json={**event_payload, "code": "EVT001"},
            headers=admin_headers,
        )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"
    assert db.events.find_one({"_id": second_id})["code"] == "EVT002"

Run:

powershell
pytest

You must still see 52 passed. All three race tests (users, create and update) still go through the shared block, so they guard it from every side.

powershell
git add .
git commit -m "refactor: share the unique-violation handling and the blind lookup test helper" -m "REFACTOR: DuplicateKeyError handling is now one context manager, unique_violation_as, used by insert_unique and by update_event. The fake that blinds the event code check moved from two test files into tests/helpers.py. Behavior is unchanged and all tests still pass. Used an AI assistant to suggest both helpers." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"A with block says 'inside here, a duplicate-key error means this business error'. Inserts and updates use the same block, so the rule lives in one place and I can't forget it on a new write."
"The test helper is a context manager, so the fake is active only around the request. My assertions afterwards read the real database."
"All three race tests passed without edits to their logic, so I know I changed structure and not behavior."

Say "next" when you see 52 passed. Next is delete: DELETE /api/events/:id. It starts the same way as update, with a failing test that a normal user gets a 403.

next

Step 47: RED, normal users can't delete an event

DELETE /api/events/:id is admin-only in the assignment. As with create and update, we start with the permission rule. The event in the test really exists, so the 403 can only come from the role. The test also checks that the event is still in the database afterwards, because a refused delete must leave the data alone.

Create backend\tests\test_events_delete.py:

python
from datetime import timedelta

from tests.helpers import make_event


def test_normal_user_cannot_delete_an_event(client, db, user_headers):
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id

    response = client.delete(f"/api/events/{event_id}", headers=user_headers)

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"
    assert db.events.count_documents({"_id": event_id}) == 1

Run:

powershell
pytest

You should see 1 failed, 52 passed, with assert 405 == 403. This time it is not a 404. The path /api/events/{id} already exists for PUT, so FastAPI says "405 Method Not Allowed" for DELETE. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test that normal users cannot delete events" -m "RED: a logged-in user with the role 'user' calling DELETE /api/events/{id} on an existing event should get 403 with the message 'Admin access required', and the event must still exist afterwards. It fails with 405 because the path does not support DELETE yet. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Delete is the most destructive admin action, so the permission rule comes first, as it did for create and update."
"The test checks the event still exists after the refused request. A 403 that still deleted the event would be a serious bug, and a status code alone wouldn't show it."
"405 versus 404: the path exists but not for this HTTP method, which tells me exactly what is missing."

Run pytest, confirm 1 failed, 52 passed with 405 == 403, and say "next" for Step 47 GREEN. It adds the delete route with the same fail-closed admin guard.

One decision I'll bring up when we build bookings: what should happen to the bookings of an event that gets deleted. The assignment doesn't say, so I'll ask you then.

next

Step 47: GREEN, add the delete route with the admin guard

This is the same plan as for update. The route exists and requires an admin, and it deletes nothing yet. Admins actually deleting an event comes from the next failing test.

Add this route to the end of backend\app\routers\events.py. No new imports are needed:

python
@router.delete(
    "/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_event(event_id: str):
    """Delete an event. Admin only. Deleting is not built yet."""
    return None

The status code is 204 No Content, which is the usual answer for a successful delete, because there is nothing to send back.

Run:

powershell
pytest

You should see 53 passed.

Commit and push:

powershell
git add .
git commit -m "feat: add admin-only delete route for events" -m "GREEN: DELETE /api/events/{id} now exists and depends on require_admin, so normal users get 403 'Admin access required' and the event stays untouched. The route does not delete anything yet, because admins actually deleting an event will be driven by the next test. Used an AI assistant to write the route." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The route reuses require_admin, so the guard runs before any delete logic. A normal user can never reach it."
"This commit only builds the guard. The route does nothing yet, and the message says so. The destructive part gets its own failing test."
"204 No Content is the standard success answer for a delete. The event is gone, so there's nothing left to return."

Run pytest, and when you see 53 passed, say "next". The Refactor step is a quick look, and I expect nothing to change. After that, the Red test is an admin deleting an event: it must answer 204, and the event must be gone from the database.

next

Step 47: REFACTOR, nothing needed

The route from this cycle is a short placeholder with the admin guard, and the test is small. There is nothing to clean up, so there is no refactor commit. Make sure your Green commit is pushed.

Step 48: RED, an admin can delete an event

Now the real behavior. An admin deletes an event, the API answers 204, and the event must be gone from the database. The test also stores a second event that must survive. A delete that wipes every event would otherwise pass this test.

Add this to the end of backend\tests\test_events_delete.py:

python
def test_admin_can_delete_an_event(client, db, admin_headers):
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id
    other_id = db.events.insert_one(make_event("EVT002", timedelta(days=20))).inserted_id

    response = client.delete(f"/api/events/{event_id}", headers=admin_headers)

    assert response.status_code == 204
    assert db.events.count_documents({"_id": event_id}) == 0
    assert db.events.count_documents({"_id": other_id}) == 1

Run:

powershell
pytest

You should see 1 failed, 53 passed. The status check passes, because the placeholder route already answers 204. The test fails on the next line with:

assert 1 == 0

The event is still in the database, because the route deletes nothing. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test that an admin can delete an event" -m "RED: DELETE /api/events/{id} as an admin should return 204 and remove only that event from the database. It fails because the route answers 204 but deletes nothing. A second event is stored to prove the delete does not remove other events. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The status code alone would hide this bug, because the placeholder already says 204. The real check is on the database, so the test looks there."
"I store a second event and check it survives. A delete that ignores the id and removes everything would still pass a test that only looks at one event."
"The failure is 1 == 0, the event count that should have dropped to zero. It tells me exactly what is missing."

Run pytest, confirm 1 failed, 53 passed with assert 1 == 0, and say "next" for Step 48 GREEN. It adds a delete_event service function. A missing event and a malformed id get their own failing tests after that, and they will reuse the helpers we already built.

next

Step 48: GREEN, delete the event

We write only what the test needs: a service function that deletes the event with that id, and a route that calls it. A missing event is not handled yet and gets its own failing test.

1. Add this function to backend\app\services\event_service.py, right after update_event:

python
def delete_event(db: Database, event_id: str) -> None:
    """Delete the event with this id."""
    db.events.delete_one({"_id": _to_object_id(event_id)})

2. In backend\app\routers\events.py, replace only the delete_event route:

python
@router.delete(
    "/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_event(event_id: str, db: Database = Depends(get_db)):
    """Delete an event. Admin only."""
    event_service.delete_event(db, event_id)

Run:

powershell
pytest

You should see 54 passed.

Commit and push:

powershell
git add .
git commit -m "feat: let an admin delete an event" -m "GREEN: DELETE /api/events/{id} now removes the event with that id from MongoDB and answers 204. An id that no event has is not handled yet and will be driven by the next test. Used an AI assistant to write the service function and route." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"delete_one with the event's id removes exactly one document. The test with a second event proves that other events survive."
"I reused _to_object_id, the helper from the update cycle. So a malformed id like abc already gets a clean 404 here, and I'll add a test to pin that down."
"I'm honest that a delete of an event that doesn't exist currently answers 204 as if it worked. The commit message says so, and the next failing test fixes it."

Run pytest, and when you see 54 passed, say "next". The Refactor step is a quick look. After that, the Red test is deleting an event that doesn't exist, which should return 404 Event not found, like update does.

next

Step 48: REFACTOR, nothing needed

delete_event is one line, and it reuses _to_object_id. The route is thin. There is nothing to clean, so there is no refactor commit. Make sure your Green commit is pushed.

Step 49: RED, deleting an event that doesn't exist

Right now the delete answers 204 even when no event has that id, as if something had been deleted. That is a quiet lie. We want the same clean answer as update: 404 Event not found. The test uses a well-formed id that nobody owns.

Add this import at the top of backend\tests\test_events_delete.py:

python
from bson import ObjectId

Then add this to the end of the file:

python
def test_deleting_a_missing_event_returns_404(client, admin_headers):
    missing_id = ObjectId()  # a valid id that no event has

    response = client.delete(f"/api/events/{missing_id}", headers=admin_headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"

Run:

powershell
pytest

You should see 1 failed, 54 passed, with:

assert 204 == 404

That is the correct red. The delete reports success for something that never existed.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for deleting an event that does not exist" -m "RED: DELETE /api/events/{id} with a well-formed id that no event has should return 404 with the message 'Event not found'. It fails because the route answers 204 as if something had been deleted. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"A delete that answers 'success' when nothing was deleted hides mistakes. An admin who mistypes an id would think the event was removed. A 404 tells them the truth."
"Some APIs make delete idempotent, which means deleting twice gives the same answer. That is a legitimate design. I chose the 404 because it matches my update route, and the frontend gets one consistent rule for 'that event isn't there'."
"The test uses an admin token and a valid body-less request, so the 404 can only come from the missing event."

Run pytest, confirm 1 failed, 54 passed with 204 == 404, and say "next" for Step 49 GREEN. It is a small change that reuses EventNotFoundError, so the central handler already knows what to do. After that I'll add a test that a malformed id on delete also gives a 404.

next

Step 49: GREEN, return 404 when nothing was deleted

delete_one tells us how many documents it removed. If the count is zero, no event had that id, so we raise EventNotFoundError. The central handler already turns that into a 404, so the route and the handler don't change.

In backend\app\services\event_service.py, replace only the delete_event function:

python
def delete_event(db: Database, event_id: str) -> None:
    """Delete the event with this id."""
    result = db.events.delete_one({"_id": _to_object_id(event_id)})
    if result.deleted_count == 0:
        raise EventNotFoundError()

Run:

powershell
pytest

You should see 55 passed.

Commit and push:

powershell
git add .
git commit -m "fix: return 404 when deleting an event that does not exist" -m "GREEN: delete_event raises EventNotFoundError when MongoDB deleted nothing, and the central handler turns it into a 404 'Event not found' instead of a misleading 204. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"I don't look the event up first. I try the delete and check how many documents it removed. That is one database call, and it avoids a gap where the event could be deleted by someone else between my check and my delete."
"Update and delete now give the same answer for a missing event, so the frontend can use one rule for 'that event isn't there'."
"The new rule took one if, because the error class, the status mapping and the id helper already existed."

Run pytest, and when you see 55 passed, say "next". The Refactor step is a quick look, and I expect nothing to change. After that, I'll add a characterization test that a malformed id on delete also gives a 404. It will pass right away, because _to_object_id already handles it, and we'll break the code on purpose to prove the test can fail.

next

Step 49: REFACTOR, nothing needed

The change from this cycle was one if on the delete result, and it reuses the error and the status mapping we already had. There is nothing to clean up, so there is no refactor commit. Make sure your Green commit is pushed.

Step 50: lock in that a malformed id on delete gives a 404

As promised, this test passes immediately, because _to_object_id already turns a bad id into EventNotFoundError. It is a characterization test. Without it, delete's behavior for ids like abc would be unguarded, since the update test only covers PUT.

Add this to the end of backend\tests\test_events_delete.py:

python
def test_deleting_with_a_malformed_id_returns_404(client, admin_headers):
    response = client.delete("/api/events/abc", headers=admin_headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"

Run:

powershell
pytest

You should see 56 passed.

Prove it can fail

Your Green commit is in, so you can safely break things. In backend\app\services\event_service.py, replace the whole body of _to_object_id with a plain conversion, so the error is no longer caught:

python
def _to_object_id(event_id: str) -> ObjectId:
    """Turn the id from a URL into a MongoDB id."""
    return ObjectId(event_id)

Run pytest. Two tests must fail, both with bson.errors.InvalidId: the new delete test and the earlier update test for a malformed id. That shows the one helper guards both routes. Then undo:

powershell
git restore app\services\event_service.py
pytest

You must be back to 56 passed.

Commit and push:

powershell
git add .
git commit -m "test: lock in that deleting with a malformed id returns 404" -m "Characterization test: it passes immediately because _to_object_id already turns a malformed id into EventNotFoundError. Verified it can fail by temporarily removing the error handling, which made both this test and the update equivalent fail, then reverting. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Update and delete both get ids from the URL, so they share one helper. When I broke that helper on purpose, both tests failed, which proves the rule lives in one place and each route has its own test."
"Anyone can type anything into a URL. A malformed id is a normal input, and the answer is the same clean 404 as for an id that doesn't exist, so a client can't learn how my ids are built."

Say "next" when you see 56 passed again. After this, the event management routes are done: create, list, search, update and delete. Before we move on to bookings, I'd like one short test that all three admin routes answer 401 when no token is sent. It will pass immediately, since the admin guard builds on the login check, but it pins the rule for every route at once.

next

Before this step, check that pytest shows 56 passed after the revert. Then continue.

Step 51: lock in that every event route needs a login

The event routes are done: create, list, search, update and delete. Each admin route has a test for a normal user (403), but only the list has a test for no token (401). This one test checks all the remaining event routes at once. It will pass immediately, because every one of them already depends on get_current_user, directly or through require_admin. It is a characterization test that pins down one rule for every route.

First add import pytest at the top of backend\tests\test_events_create.py, if it isn't there already (it should be, from the earlier parametrized test). Then create backend\tests\test_events_auth.py:

python
import pytest

# A well-formed id, so a missing guard shows up as a 404 and not a crash.
SOME_EVENT_ID = "64b7f0c2a1b2c3d4e5f60718"


@pytest.mark.parametrize(
    "method, path",
    [
        ("POST", "/api/events"),
        ("GET", "/api/events/search"),
        ("PUT", f"/api/events/{SOME_EVENT_ID}"),
        ("DELETE", f"/api/events/{SOME_EVENT_ID}"),
    ],
)
def test_event_routes_require_a_login(client, event_payload, method, path):
    response = client.request(method, path, json=event_payload)

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"

The listing route GET /api/events already has its own test. I send a valid body to every route, so a 422 can't hide a missing guard.

Run:

powershell
pytest

You should see 60 passed (one new test per route).

Prove it can fail

Your last commit is in, so you can safely break things. In backend\app\routers\events.py, delete the line dependencies=[Depends(require_admin)], from the delete route only. Run pytest. The DELETE case must fail with assert 404 == 401, and the other three must still pass, which shows each route is checked on its own. Then undo:

powershell
git restore app\routers\events.py
pytest

You must be back to 60 passed.

powershell
git add .
git commit -m "test: lock in that every event route needs a login" -m "Characterization test: it passes immediately because create, search, update and delete all depend on get_current_user, directly or through require_admin, so a request without a token gets 401 'Not authenticated'. Verified it can fail by temporarily removing the guard from the delete route, which failed only the DELETE case, then reverting. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"One parametrized test covers every event route, and each route reports separately. A new event route later is one extra line in the list."
"The test sends a valid body to every route, so the 401 can only be about the missing login."
"I removed one guard and only that route's case failed. That proves the cases are independent and each one checks its own route."
What's next: bookings

Event management is complete. Next are the booking rules, which are the heart of the assignment: seats, ticket counts, past events and cancellation. We start with POST /api/events/:id/book.

One decision before we get there, and I'll go with my default if you don't answer: what happens when an admin deletes an event that has bookings? The assignment doesn't say. My default is that the delete is refused with a 409, so nobody loses a booking by accident, and an admin must cancel or resolve them first. Tell me if you want something else.

Say "next" when you see 60 passed again. The first Red test is a normal user booking tickets: it expects 201, a booking with the total price, and the seats going down.

next

Step 52: RED, a user books tickets

This is the first booking test, and it describes the whole happy path. A logged-in normal user books 2 tickets for an event priced at 500, with 10 seats. The test checks three things:

What the API says: a 201 with a booking that has the user, the event, the ticket count, the total price (price × tickets), a booking time and the status confirmed.
What the API did to the seats: they drop from 10 to 8.
What was stored: exactly one booking record exists.

The test gets the user's id from /api/auth/me, so it proves the booking belongs to the logged-in user and not to someone else.

Create backend\tests\test_bookings_create.py:

python
from datetime import timedelta

from tests.helpers import make_event


def test_user_can_book_tickets(client, db, user_headers):
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), ticket_price=500, seats_available=10)
    ).inserted_id
    me = client.get("/api/auth/me", headers=user_headers).json()

    response = client.post(
        f"/api/events/{event_id}/book", json={"tickets": 2}, headers=user_headers
    )

    assert response.status_code == 201
    body = response.json()
    assert body["id"]
    assert body["event_id"] == str(event_id)
    assert body["user_id"] == me["id"]
    assert body["tickets"] == 2
    assert body["total_price"] == 1000.0
    assert body["status"] == "confirmed"
    assert body["booked_at"]
    assert db.events.find_one({"_id": event_id})["seats_available"] == 8
    assert db.bookings.count_documents({}) == 1

Run:

powershell
pytest

You should see 1 failed, 60 passed, with assert 404 == 201. The route POST /api/events/{id}/book doesn't exist yet. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for booking tickets" -m "RED: a logged-in user booking 2 tickets with POST /api/events/{id}/book should get 201 with a confirmed booking that has the user, event, ticket count, total price (ticket price times tickets) and booking time, the event's seats should drop by 2, and one booking record should be stored. It fails with 404 because the booking route does not exist yet. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"This test follows the assignment's booking record rule field by field: user, event, number of tickets, total price, date and time of booking, and status."
"The price is 500 and the user books 2, so the total of 1000 can only be right if the server really multiplied them. A test with a price of 1 could pass by accident."
"I check the seats in the database, not just in the response. That is the part that matters: the booking must really use up the seats."
"I take the user id from /me and compare it to the booking. That proves the booking belongs to the person who is logged in, and that the client can't choose whose booking it is."
"This is only the happy path. The rules from the assignment each get their own failing test next: too many tickets, zero tickets, a non-whole number, a past event, and a sold-out event."

My earlier default still stands: deleting an event that has bookings will be refused with a 409. We'll handle it with its own test once bookings exist.

Run pytest, confirm 1 failed, 60 passed with 404 == 201, and say "next" for Step 52 GREEN. It is a bigger step than most, because it adds the booking schemas, a booking service, and the route. I'll keep it to the minimum the test needs.

next

Step 52: GREEN, book the tickets

This is a bigger step than most, but each piece is small. We write only what the test needs: two booking schemas, a booking service, and the route. Nothing checks the ticket count, the seats, the date or whether the event exists yet. Each of those gets its own failing test, so the commit message says so.

1. Add these two classes to the end of backend\app\schemas.py:

python
class BookingCreate(BaseModel):
    """Data a user sends to book tickets."""

    tickets: int


class BookingResponse(BaseModel):
    """A booking as we send it back."""

    id: str
    event_id: str
    user_id: str
    tickets: int
    total_price: float
    status: str
    booked_at: datetime

2. Create backend\app\services\booking_service.py:

python
from datetime import datetime, timezone

from bson import ObjectId
from pymongo.database import Database

from app.schemas import BookingResponse, UserResponse


def book_tickets(
    db: Database, event_id: str, user: UserResponse, tickets: int
) -> BookingResponse:
    """Book tickets for a user, use up the seats and return the booking."""
    event = db.events.find_one({"_id": ObjectId(event_id)})

    booking = {
        "user_id": ObjectId(user.id),
        "event_id": event["_id"],
        "tickets": tickets,
        # The price is saved at booking time, so later price changes don't affect it.
        "total_price": event["ticket_price"] * tickets,
        "status": "confirmed",
        "booked_at": datetime.now(timezone.utc),
    }
    db.events.update_one(
        {"_id": event["_id"]}, {"$inc": {"seats_available": -tickets}}
    )
    db.bookings.insert_one(booking)  # MongoDB adds the "_id" to this dict.
    return to_booking_response(booking)


def to_booking_response(booking: dict) -> BookingResponse:
    """Turn a stored booking document into the details we send out."""
    return BookingResponse(
        id=str(booking["_id"]),
        event_id=str(booking["event_id"]),
        user_id=str(booking["user_id"]),
        tickets=booking["tickets"],
        total_price=booking["total_price"],
        status=booking["status"],
        booked_at=booking["booked_at"],
    )

3. Replace backend\app\routers\events.py (the whole file, so no edit is missed):

python
from datetime import date

from fastapi import APIRouter, Depends, status
from pymongo.database import Database

from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.schemas import (
    BookingCreate,
    BookingResponse,
    EventCreate,
    EventResponse,
    UserResponse,
)
from app.services import booking_service, event_service

router = APIRouter(prefix="/api", tags=["events"])


@router.post(
    "/events",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_event(event: EventCreate, db: Database = Depends(get_db)):
    """Create an event. Admin only."""
    return event_service.create_event(db, event)


@router.get(
    "/events",
    response_model=list[EventResponse],
    dependencies=[Depends(get_current_user)],
)
def list_events(db: Database = Depends(get_db)):
    """List events. Any logged-in user may call this."""
    return event_service.list_events(db)


@router.put(
    "/events/{event_id}",
    response_model=EventResponse,
    dependencies=[Depends(require_admin)],
)
def update_event(
    event_id: str, event: EventCreate, db: Database = Depends(get_db)
):
    """Update an event. Admin only."""
    return event_service.update_event(db, event_id, event)


@router.delete(
    "/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_event(event_id: str, db: Database = Depends(get_db)):
    """Delete an event. Admin only."""
    event_service.delete_event(db, event_id)


@router.get(
    "/events/search",
    response_model=list[EventResponse],
    dependencies=[Depends(get_current_user)],
)
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: Database = Depends(get_db),
):
    """Search events. Any logged-in user may call this."""
    return event_service.search_events(
        db,
        name=name,
        venue=venue,
        category=category,
        min_price=min_price,
        max_price=max_price,
        date_from=date_from,
        date_to=date_to,
    )


@router.post(
    "/events/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def book_event(
    event_id: str,
    booking: BookingCreate,
    current_user: UserResponse = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    """Book tickets for an event. Any logged-in user may call this."""
    return booking_service.book_tickets(db, event_id, current_user, booking.tickets)

Run:

powershell
pytest

You should see 61 passed.

Commit and push:

powershell
git add .
git commit -m "feat: let a user book tickets for an event" -m "GREEN: POST /api/events/{id}/book creates a confirmed booking with the user, event, ticket count, total price (ticket price times tickets) and booking time, and reduces the event's seats by the number of tickets. The ticket count rules, past and sold-out events, a missing event and a malformed id are not handled yet and will be driven by the next tests. Used an AI assistant to write the schemas, service and route." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The booking comes from three sources: the logged-in user from the token, the event from the URL, and only the ticket count from the request body. The client can't choose whose booking it is or what it costs."
"The total price is calculated on the server and saved in the booking. If an admin changes the event's price later, existing bookings keep the price the customer agreed to. That is the assignment's 'ticket price at the time of booking'."
"$inc with a negative number lowers the seat count inside the database, instead of reading the number, subtracting in Python and writing it back."
"I know this version is unsafe on purpose. Two users booking the last seat at the same moment could both succeed, because nothing checks the seats yet. The commit message lists what's missing, and the race condition will get its own test once the seat check exists."

Run pytest, and when you see 61 passed, say "next". The Refactor step has a real job: the booking service and the event service each need to turn a URL id into a MongoDB id, and I'd rather not import a private helper across files. After that comes the first booking rule from the assignment: the Red test that a ticket count larger than the seats available is rejected with a clear error, and that the seats don't change.

next

Step 52: REFACTOR, a shared id helper

The booking service needs to turn an event id from the URL into a MongoDB id, and _to_object_id is private to event_service.py. Booking will also need it for booking ids when we build cancellation, and that needs a different error (booking not found, not event not found). So we move the helper to database.py and let the caller choose the error.

This stays a pure refactor. The booking service doesn't use the helper yet, because a missing or malformed event on booking will get its own failing tests first.

1. Replace backend\app\database.py:

python
from contextlib import contextmanager

from bson import ObjectId
from bson.errors import InvalidId
from pymongo import ASCENDING, MongoClient
from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.config import settings


def create_mongo_client() -> MongoClient:
    """Build the MongoDB client. tz_aware makes dates come back labelled as UTC."""
    return MongoClient(settings.mongodb_url, tz_aware=True)


client = create_mongo_client()


def get_db() -> Database:
    """Return the application database. Used as a FastAPI dependency."""
    return client[settings.database_name]


def ensure_indexes(db: Database) -> None:
    """Create the rules the database must enforce itself. Safe to run many times."""
    db.users.create_index([("email", ASCENDING)], unique=True)
    db.events.create_index([("code", ASCENDING)], unique=True)


def to_object_id(value: str, error_class: type[Exception]) -> ObjectId:
    """Turn an id from a URL into a MongoDB id. A malformed id raises the given error."""
    try:
        return ObjectId(value)
    except InvalidId as invalid:
        # No document can have an id like this.
        raise error_class() from invalid


@contextmanager
def unique_violation_as(error_class: type[Exception]):
    """Inside this block, a write refused by a unique index raises the given error."""
    try:
        yield
    except DuplicateKeyError as duplicate:
        raise error_class() from duplicate


def insert_unique(
    collection: Collection, document: dict, error_class: type[Exception]
) -> None:
    """Insert a document. If a unique index refuses it, raise the given error instead."""
    with unique_violation_as(error_class):
        collection.insert_one(document)  # MongoDB adds the "_id" to this dict.

2. In backend\app\services\event_service.py:

Delete the line from bson.errors import InvalidId. Keep from bson import ObjectId, because _code_is_taken still uses it.
Change the database import line to:
python
from app.database import insert_unique, to_object_id, unique_violation_as
Delete the whole _to_object_id function.
In update_event, change object_id = _to_object_id(event_id) to:
python
    object_id = to_object_id(event_id, EventNotFoundError)
Replace the delete_event function:
python
def delete_event(db: Database, event_id: str) -> None:
    """Delete the event with this id."""
    result = db.events.delete_one({"_id": to_object_id(event_id, EventNotFoundError)})
    if result.deleted_count == 0:
        raise EventNotFoundError()

Don't touch the tests. Run:

powershell
pytest

You must still see 61 passed. The malformed-id tests for update and delete guard the moved helper.

powershell
git add .
git commit -m "refactor: move id conversion to database.py and let callers choose the error" -m "REFACTOR: to_object_id is now shared, so booking can use it for event ids and cancellation can use it for booking ids with a different not-found error. Update and delete behave as before and all tests still pass. Used an AI assistant to suggest the move." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview: "The helper was private to one service, and I knew bookings would need it with a different error. So I made the error a parameter and moved it somewhere shared, while the existing tests kept proving that nothing changed."

Step 53: RED, more tickets than seats

The first booking rule from the assignment: the number of tickets must not exceed the seats available, and an invalid request must be rejected with a clear error while the seats stay as they are. I'll use 409 Conflict with the message Not enough seats available, because the request is well-formed but conflicts with the current state of the event.

Add this to the end of backend\tests\test_bookings_create.py:

python
def test_booking_more_tickets_than_seats_is_rejected(client, db, user_headers):
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=5)
    ).inserted_id

    response = client.post(
        f"/api/events/{event_id}/book", json={"tickets": 6}, headers=user_headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Not enough seats available"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 5
    assert db.bookings.count_documents({}) == 0

Run:

powershell
pytest

You should see 1 failed, 61 passed, with assert 201 == 409. The API happily books 6 tickets for 5 seats. That is the correct red.

powershell
git add .
git commit -m "test: add failing test for booking more tickets than seats" -m "RED: booking 6 tickets for an event with 5 seats should return 409 'Not enough seats available', leave the seats at 5 and store no booking. It fails because the booking goes through and the seats go negative. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The test checks three things: the clear error, that the seats didn't change, and that no booking was stored. The assignment says seats must not change on an invalid request, and the test proves it."
"I chose 409 because the request is valid in shape (6 is a fine number), but it conflicts with the event's current state. A request with 0 or -1 tickets is different: that is bad data and will be a 422."
"I use 6 against 5 seats, one more than possible, because the edge is where this bug lives. A separate test will check that booking exactly the 5 remaining seats works."

Run pytest, confirm 1 failed, 61 passed with 201 == 409, and say "next" for Step 53 GREEN.

next

Step 53: GREEN, refuse more tickets than seats

We write only what the test needs: a new business error, its 409 mapping, and one check in the booking service. As the commit message says, this check is the simple "read, compare, write" version, which two simultaneous bookings can beat. The atomic version gets its own failing test later.

1. Add this to the end of backend\app\errors.py:

python
class NotEnoughSeatsError(DomainError):
    """Raised when someone books more tickets than the event has seats left."""

    message = "Not enough seats available"

2. Replace backend\app\error_handlers.py:

python
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.errors import (
    AdminRequiredError,
    DomainError,
    EmailAlreadyRegisteredError,
    EventCodeAlreadyExistsError,
    EventNotFoundError,
    InvalidCredentialsError,
    NotAuthenticatedError,
    NotEnoughSeatsError,
)

# Which HTTP status each business error should produce.
STATUS_BY_ERROR: dict[type[DomainError], int] = {
    EmailAlreadyRegisteredError: status.HTTP_409_CONFLICT,
    EventCodeAlreadyExistsError: status.HTTP_409_CONFLICT,
    NotEnoughSeatsError: status.HTTP_409_CONFLICT,
    EventNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidCredentialsError: status.HTTP_401_UNAUTHORIZED,
    NotAuthenticatedError: status.HTTP_401_UNAUTHORIZED,
    AdminRequiredError: status.HTTP_403_FORBIDDEN,
}


def register_error_handlers(application: FastAPI) -> None:
    """Turn business errors raised anywhere in the app into clean JSON responses."""

    @application.exception_handler(DomainError)
    async def handle_domain_error(request: Request, error: DomainError):
        code = STATUS_BY_ERROR.get(type(error), status.HTTP_400_BAD_REQUEST)
        return JSONResponse(status_code=code, content={"detail": error.message})

3. In backend\app\services\booking_service.py, add this import at the top, with the other imports:

python
from app.errors import NotEnoughSeatsError

Then replace only the book_tickets function:

python
def book_tickets(
    db: Database, event_id: str, user: UserResponse, tickets: int
) -> BookingResponse:
    """Book tickets for a user, use up the seats and return the booking."""
    event = db.events.find_one({"_id": ObjectId(event_id)})

    if tickets > event["seats_available"]:
        raise NotEnoughSeatsError()

    booking = {
        "user_id": ObjectId(user.id),
        "event_id": event["_id"],
        "tickets": tickets,
        # The price is saved at booking time, so later price changes don't affect it.
        "total_price": event["ticket_price"] * tickets,
        "status": "confirmed",
        "booked_at": datetime.now(timezone.utc),
    }
    db.events.update_one(
        {"_id": event["_id"]}, {"$inc": {"seats_available": -tickets}}
    )
    db.bookings.insert_one(booking)  # MongoDB adds the "_id" to this dict.
    return to_booking_response(booking)

The only new part is the if check and its raise, placed before anything is written. A refused booking therefore changes nothing: no seats used, no booking saved.

Run:

powershell
pytest

You should see 62 passed.

Commit and push:

powershell
git add .
git commit -m "feat: refuse bookings for more tickets than the seats available" -m "GREEN: book_tickets raises NotEnoughSeatsError when the ticket count is above the event's seats, before anything is written, and the central handler turns it into a 409 'Not enough seats available'. This is a read-then-write check, so two simultaneous bookings could still oversell; an atomic version will be driven by a later test. Used an AI assistant to write the check and error." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The check runs before any write, so a refused booking leaves no trace. The seats stay the same and no booking is stored, which is what the assignment asks for."
"I used > and not >=. Booking exactly the seats that are left is allowed, and I'll add a test that pins that edge."
"Adding the rule took one error class, one line in the status table and one if. No route changed."
"I know this check can be beaten. If two users both read '1 seat left' and both pass the check, the event is oversold. The proper fix is to make the database do the check and the subtraction in one step. I'll drive that with a test that simulates the race, as I did for duplicate emails and event codes."

Run pytest, and when you see 62 passed, say "next". The Refactor step is a quick look. After that come the other ticket count rules from the assignment: zero, negative or non-whole numbers must be rejected with a clear error. Those are bad data, so they will be 422 and come from the schema.

=============================== short test summary info ================================ 
FAILED tests/test_bookings_create.py::test_booking_more_tickets_than_seats_is_rejected - assert 201 == 409
FAILED tests/test_events_update.py::test_admin_can_update_an_event - NameError: name '_to_object_id' is not defined
FAILED tests/test_events_update.py::test_updating_a_missing_event_returns_404 - NameError: name '_to_object_id' is not defined
FAILED tests/test_events_update.py::test_updating_with_a_malformed_id_returns_404 - NameError: name '_to_object_id' is not defined
FAILED tests/test_events_update.py::test_updating_to_a_code_another_event_uses_returns_409 - NameError: name '_to_object_id' is not defined
FAILED tests/test_events_update.py::test_duplicate_code_slipping_past_the_update_check_returns_409 - assert 500 == 409
============================ 6 failed, 56 passed in 27.35s ============================= 
PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\backend>

Two separate things are in this output.

1. The NameError: name '_to_object_id' is not defined failures are a real problem. In the Step 52 refactor, database.py got the new shared to_object_id, and _to_object_id was deleted from event_service.py. But update_event still calls the old name. That one-line change was easy to miss among the other edits. The delete tests pass, so that part landed. The last failure (assert 500 == 409) is the same bug in disguise: the NameError becomes a 500.

The safest fix is to replace the whole file, so nothing depends on a partial edit. Replace backend\app\services\event_service.py with:

python
import re
from datetime import date, datetime, time, timedelta, timezone

from bson import ObjectId
from pymongo import ASCENDING, ReturnDocument
from pymongo.database import Database

from app.database import insert_unique, to_object_id, unique_violation_as
from app.errors import EventCodeAlreadyExistsError, EventNotFoundError
from app.schemas import EventCreate, EventResponse


def create_event(db: Database, data: EventCreate) -> EventResponse:
    """Save a new event and return it with its generated id."""
    if _code_is_taken(db, data.code):
        raise EventCodeAlreadyExistsError()

    document = data.model_dump()
    insert_unique(db.events, document, EventCodeAlreadyExistsError)
    return to_event_response(document)


def update_event(db: Database, event_id: str, data: EventCreate) -> EventResponse:
    """Replace an event's details and return the updated event."""
    object_id = to_object_id(event_id, EventNotFoundError)

    if _code_is_taken(db, data.code, ignoring=object_id):
        raise EventCodeAlreadyExistsError()

    # If another request took this code after our quick check, the unique
    # index refuses the write and we raise a clean business error.
    with unique_violation_as(EventCodeAlreadyExistsError):
        updated = db.events.find_one_and_update(
            {"_id": object_id},
            {"$set": data.model_dump()},
            return_document=ReturnDocument.AFTER,
        )

    if updated is None:
        raise EventNotFoundError()
    return to_event_response(updated)


def delete_event(db: Database, event_id: str) -> None:
    """Delete the event with this id."""
    result = db.events.delete_one({"_id": to_object_id(event_id, EventNotFoundError)})
    if result.deleted_count == 0:
        raise EventNotFoundError()


def list_events(db: Database) -> list[EventResponse]:
    """Return the events that have not started yet, soonest first."""
    return _find_upcoming_events(db, {})


def search_events(
    db: Database,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> list[EventResponse]:
    """Return upcoming events matching the search, soonest first."""
    query: dict = {}
    if name:
        query["name"] = _contains_text(name)
    if venue:
        query["venue"] = _contains_text(venue)
    if category:
        query["category"] = _equals_text(category)

    price = _bounds(min_price, max_price)
    if price:
        query["ticket_price"] = price

    starts = _bounds(
        _start_of_day(date_from) if date_from is not None else None,
        # Everything before the start of the next day, so the last day is included.
        _start_of_day(date_to + timedelta(days=1)) if date_to is not None else None,
        upper_inclusive=False,
    )
    if starts:
        query["starts_at"] = starts

    return _find_upcoming_events(db, query)


def to_event_response(event: dict) -> EventResponse:
    """Turn a stored event document into the details we send out."""
    return EventResponse(
        id=str(event["_id"]),
        code=event["code"],
        name=event["name"],
        venue=event["venue"],
        category=event["category"],
        starts_at=event["starts_at"],
        ticket_price=event["ticket_price"],
        seats_available=event["seats_available"],
    )


def _code_is_taken(
    db: Database, code: str, ignoring: ObjectId | None = None
) -> bool:
    """Quick friendly check. The unique index is the final guard."""
    query: dict = {"code": code}
    if ignoring is not None:
        # An event never conflicts with its own code.
        query["_id"] = {"$ne": ignoring}
    return db.events.find_one(query) is not None


def _contains_text(text: str) -> dict:
    """Filter for 'contains this text', ignoring capital letters."""
    # re.escape makes the text match literally, so characters like "." or "("
    # typed by a user can't change the meaning of the search.
    return {"$regex": re.escape(text), "$options": "i"}


def _equals_text(text: str) -> dict:
    """Filter for 'is exactly this text', ignoring capital letters."""
    # The anchors ^ and $ make the whole value match, not just a part of it.
    return {"$regex": f"^{re.escape(text)}$", "$options": "i"}


def _bounds(lower=None, upper=None, upper_inclusive: bool = True) -> dict:
    """Filter for 'from lower to upper'. A missing bound is simply left out."""
    bounds: dict = {}
    if lower is not None:  # "is not None" so a bound of 0 still counts.
        bounds["$gte"] = lower
    if upper is not None:
        bounds["$lte" if upper_inclusive else "$lt"] = upper
    return bounds


def _start_of_day(day: date) -> datetime:
    """The first moment of the given day, in UTC."""
    return datetime.combine(day, time.min, tzinfo=timezone.utc)


def _find_upcoming_events(db: Database, query: dict) -> list[EventResponse]:
    """Run a query, keep only events that have not started, soonest first."""
    # This sits on the same field as any date range in the query, and
    # MongoDB requires every condition on a field to hold.
    starts = {**query.get("starts_at", {}), "$gt": datetime.now(timezone.utc)}
    cursor = db.events.find({**query, "starts_at": starts}).sort(
        "starts_at", ASCENDING
    )
    return [to_event_response(event) for event in cursor]

Run pytest. The five NameError failures must be gone. You should see 1 failed, 61 passed.

2. The remaining failure, assert 201 == 409, is the Step 53 red test. It means the Green change from my last message isn't in your code yet. Your counts fit that: 62 tests, and only the red one fails once the first problem is fixed. Apply the three parts of the Step 53 Green:

Add NotEnoughSeatsError to the end of errors.py.
Replace error_handlers.py.
Add the import and replace book_tickets in booking_service.py.

Then run pytest. You should see 62 passed.

Commit

Commit the fix first, then the Green. Don't rewrite history if you already pushed the half-applied refactor. A new commit keeps the history honest:

powershell
git add app\services\event_service.py
git commit -m "fix: finish moving id conversion in the event service" -m "The refactor that moved id conversion to database.py left update_event calling the removed _to_object_id, which broke the update tests with a NameError. update_event now uses to_object_id, and the whole service file was replaced to avoid a partial edit. Used an AI assistant to write the fix." -m "Co-authored-by: Claude <noreply@anthropic.com>"

Then the Step 53 Green commit:

powershell
git add .
git commit -m "feat: refuse bookings for more tickets than the seats available" -m "GREEN: book_tickets raises NotEnoughSeatsError when the ticket count is above the event's seats, before anything is written, and the central handler turns it into a 409 'Not enough seats available'. This is a read-then-write check, so two simultaneous bookings could still oversell; an atomic version will be driven by a later test. Used an AI assistant to write the check and error." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"I did a refactor across several files, and the test suite caught that one call was left behind: five tests failed with a NameError, and I could see exactly which. That is what the tests are for."
"The fix went in a new commit with an honest message, and I didn't rewrite pushed history. Anyone reading the log can see what happened."
"After a multi-file refactor I replace the whole file instead of editing lines by hand. It's slower to read but it can't leave an old call behind."

Run pytest, and when you see 62 passed, say "next". Then we do the Refactor look for Step 53, followed by the ticket-count rules: zero, negative and non-whole numbers.

next

Before this step, check that pytest shows 62 passed after the fix. Then continue.

Step 53: REFACTOR, nothing needed

book_tickets reads top to bottom: find the event, check the seats, build the booking, use up the seats, save. The new error took one class and one line in the status table. The raw ObjectId(event_id) in the booking service looks like something to clean up, but a missing or malformed event on booking will get its own failing tests soon. We'll switch to the shared to_object_id then, with a test protecting the change. There is no refactor commit this time.

Step 54: RED, ticket counts that make no sense

The assignment says the ticket count must be a whole number of at least 1. Right now tickets is only declared as an int, so zero and negative numbers get through. A negative count is the worst case: it would add seats to the event and produce a negative total price.

These are bad data and not a conflict with the event's state, so the answer is 422, the same as other invalid input, and it comes from the schema. The test checks that the seats stay as they were and that no booking is stored.

First add import pytest at the top of backend\tests\test_bookings_create.py. Then add this to the end of the file:

python
@pytest.mark.parametrize("bad_tickets", [0, -1, 1.5])
def test_booking_an_invalid_ticket_count_is_rejected(
    client, db, user_headers, bad_tickets
):
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=5)
    ).inserted_id

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": bad_tickets},
        headers=user_headers,
    )

    assert response.status_code == 422
    assert db.events.find_one({"_id": event_id})["seats_available"] == 5
    assert db.bookings.count_documents({}) == 0

Run:

powershell
pytest

You should see 2 failed, 63 passed. The cases 0 and -1 fail with assert 201 == 422. The case 1.5 already passes, because Pydantic rejects a fractional number for an int field on its own. That is expected, and I'm telling you now so it doesn't look like a mistake. The 1.5 case is a characterization case: it stays in the test to pin the "whole number" rule.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for invalid ticket counts" -m "RED: booking with 0, -1 or 1.5 tickets should return 422, leave the seats unchanged and store no booking. The 0 and -1 cases fail because the booking goes through (a negative count would even add seats); the 1.5 case already passes because the field is an integer. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The assignment says 'a whole number of at least 1'. I test three kinds of bad input: zero, a negative number and a fraction, and for each one I check the seats didn't change and nothing was saved."
"A negative ticket count is dangerous in a booking system, because it can add seats back and produce a negative price. That's why I check the seats in the database, not just the status code."
"One of the three cases passed straight away, because the field is already an integer and rejects 1.5. I keep it in the test anyway, since it pins down a rule from the assignment."
"I chose 422 for these, and 409 for 'not enough seats'. The first is bad data in the request, and the second is a valid request that conflicts with the event's current state."

Run pytest, confirm 2 failed, 63 passed with 201 == 422 for 0 and -1, and say "next" for Step 54 GREEN. It is a one-line schema change.

next

Step 54: GREEN, require at least 1 ticket

It's a one-line schema change. In backend\app\schemas.py, replace only the BookingCreate class:

python
class BookingCreate(BaseModel):
    """Data a user sends to book tickets."""

    tickets: int = Field(ge=1)

Field is already imported at the top of the file. ge=1 means "greater than or equal to 1". FastAPI checks the body against this schema before the route runs, so a bad count never reaches the booking service.

Run:

powershell
pytest

You should see 65 passed. If the 0 and -1 cases still fail with 201 == 422, check that the edit landed in the file your terminal is using:

powershell
Select-String -Path app\schemas.py -Pattern "ge=1"

Commit and push:

powershell
git add .
git commit -m "feat: require at least one ticket when booking" -m "GREEN: tickets in BookingCreate now has ge=1, so a count of 0 or a negative number gets a 422 response before the booking logic runs, and the seats and bookings stay untouched. Used an AI assistant to suggest the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Two layers cover the assignment's 'whole number of at least 1'. The int type rejects fractions, and ge=1 rejects zero and negatives. Both happen in the schema, so the booking service can assume it receives a sane number."
"This closes a real hole. Before this change, a count of -3 would have added three seats to the event and saved a booking with a negative price."
"The rule lives in one place, so a policy change, like a maximum of 10 tickets per booking, is one more argument in Field(...)."

Run pytest, and when you see 65 passed, say "next". The Refactor step is a quick look, and I expect nothing to change. After that comes a characterization test that booking exactly all the remaining seats works, since it pins the edge of the "not enough seats" rule. Then the other booking rules: past events, sold-out events, a missing event and a malformed id.

next

Step 54: REFACTOR, nothing needed

The change from this cycle was one argument in the schema (Field(ge=1)). The new test is parametrized, so the three bad counts are already one test. There is no refactor commit. Make sure your Green commit is pushed.

Step 55: lock in the seat edges

Two details of the "not enough seats" rule are easy to break by accident, and neither has a test yet:

Booking exactly the seats that are left must work. The check uses >, and a slip to >= would refuse the last seats.
An event with no seats left must refuse any booking. This is the "sold out" case from the assignment.

Both tests pass immediately, because the code already behaves this way. They are characterization tests.

Add this to the end of backend\tests\test_bookings_create.py:

python
def test_booking_exactly_the_remaining_seats_works(client, db, user_headers):
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=5)
    ).inserted_id

    response = client.post(
        f"/api/events/{event_id}/book", json={"tickets": 5}, headers=user_headers
    )

    assert response.status_code == 201
    assert db.events.find_one({"_id": event_id})["seats_available"] == 0
    assert db.bookings.count_documents({}) == 1


def test_booking_a_sold_out_event_is_rejected(client, db, user_headers):
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=0)
    ).inserted_id

    response = client.post(
        f"/api/events/{event_id}/book", json={"tickets": 1}, headers=user_headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Not enough seats available"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 0
    assert db.bookings.count_documents({}) == 0

Run:

powershell
pytest

You should see 67 passed.

Prove they can fail

Your Green commit is in, so you can safely break things. Do the two experiments one at a time, and undo each one before the next. Both change backend\app\services\booking_service.py.

Experiment 1: the edge. Change if tickets > event["seats_available"]: to if tickets >= event["seats_available"]:. Run pytest. The exact-seats test must fail with assert 409 == 201. Then:

powershell
git restore app\services\booking_service.py

Experiment 2: the check itself. Put a # in front of the if line and the raise line, so the check never runs. Run pytest. The sold-out test must fail with assert 201 == 409, and so must the earlier more-than-seats test. Then:

powershell
git restore app\services\booking_service.py
pytest

You must be back to 67 passed.

powershell
git add .
git commit -m "test: lock in the seat edges of the booking rule" -m "Characterization tests: they pass immediately because the seat check uses a strict greater-than, so booking exactly the remaining seats works and a sold-out event refuses any booking. Verified they can fail by temporarily changing > to >= and by disabling the check, then reverting. Used an AI assistant to write the tests." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Range bugs live at the edges. One test books exactly what's left, and one books against zero seats. A change from > to >= breaks the first, and removing the check breaks the second."
"'Sold out' needs no special code. It is just the not-enough-seats rule with zero seats. The test proves that, so the frontend can rely on the 409 for a sold-out event."
"I broke the code in two different ways, one per test, and watched the right test fail each time."

Say "next" when you see 67 passed again. The next rule from the assignment is no past events: an event whose date and time have already passed cannot be booked. The Red test will book an event that started yesterday and expect a clear error, with the seats unchanged.

next

Before this step, check that pytest shows 67 passed after the last revert. Then continue.

Step 56: RED, a past event can't be booked

The next rule from the assignment: an event whose date and time have already passed cannot be booked. I'll use 409 Conflict with the message Event has already started. The request is valid, but it conflicts with the event's current state, like the seats rule.

The event in the test has plenty of seats, so the failure can only be about the date. The test also checks that the seats didn't change and that no booking was stored.

Add this to the end of backend\tests\test_bookings_create.py:

python
def test_booking_a_past_event_is_rejected(client, db, user_headers):
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=-1), seats_available=10)
    ).inserted_id

    response = client.post(
        f"/api/events/{event_id}/book", json={"tickets": 1}, headers=user_headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event has already started"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 10
    assert db.bookings.count_documents({}) == 0

Run:

powershell
pytest

You should see 1 failed, 67 passed, with assert 201 == 409. The API happily books an event that started yesterday. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for booking a past event" -m "RED: booking an event that started yesterday should return 409 'Event has already started', leave the seats unchanged and store no booking. The event has plenty of seats, so only the date can cause the refusal. It fails because the booking goes through. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"This rule comes straight from the assignment: an event whose date and time have passed can't be booked. I use the word 'started' in the message, because a user thinks of an event as unbookable from the moment it begins."
"The event has 10 seats and I book 1, so the seats rule can't be the reason for the refusal. A test should fail only for the reason in its name."
"Like every refused booking, it must leave no trace. The test checks that the seats are unchanged and that no booking was stored."
"The frontend rule 'the Book button is disabled if the event has already started' is only a convenience. The server enforces the rule, because a client can always send the request by hand."

Run pytest, confirm 1 failed, 67 passed with 201 == 409, and say "next" for Step 56 GREEN. It adds one error class, one line in the status table and one check in the booking service.

next

Step 56: GREEN, refuse to book an event that has started

We add one error class, one line in the status table and one check in the booking service. The check runs before anything is written, so a refused booking leaves no trace.

1. Add this to the end of backend\app\errors.py:

python
class EventAlreadyStartedError(DomainError):
    """Raised when someone tries to book an event whose start time has passed."""

    message = "Event has already started"

2. Replace backend\app\error_handlers.py:

python
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.errors import (
    AdminRequiredError,
    DomainError,
    EmailAlreadyRegisteredError,
    EventAlreadyStartedError,
    EventCodeAlreadyExistsError,
    EventNotFoundError,
    InvalidCredentialsError,
    NotAuthenticatedError,
    NotEnoughSeatsError,
)

# Which HTTP status each business error should produce.
STATUS_BY_ERROR: dict[type[DomainError], int] = {
    EmailAlreadyRegisteredError: status.HTTP_409_CONFLICT,
    EventCodeAlreadyExistsError: status.HTTP_409_CONFLICT,
    NotEnoughSeatsError: status.HTTP_409_CONFLICT,
    EventAlreadyStartedError: status.HTTP_409_CONFLICT,
    EventNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidCredentialsError: status.HTTP_401_UNAUTHORIZED,
    NotAuthenticatedError: status.HTTP_401_UNAUTHORIZED,
    AdminRequiredError: status.HTTP_403_FORBIDDEN,
}


def register_error_handlers(application: FastAPI) -> None:
    """Turn business errors raised anywhere in the app into clean JSON responses."""

    @application.exception_handler(DomainError)
    async def handle_domain_error(request: Request, error: DomainError):
        code = STATUS_BY_ERROR.get(type(error), status.HTTP_400_BAD_REQUEST)
        return JSONResponse(status_code=code, content={"detail": error.message})

3. In backend\app\services\booking_service.py, change the errors import line to:

python
from app.errors import EventAlreadyStartedError, NotEnoughSeatsError

Then replace only the book_tickets function:

python
def book_tickets(
    db: Database, event_id: str, user: UserResponse, tickets: int
) -> BookingResponse:
    """Book tickets for a user, use up the seats and return the booking."""
    event = db.events.find_one({"_id": ObjectId(event_id)})
    now = datetime.now(timezone.utc)

    if event["starts_at"] <= now:
        raise EventAlreadyStartedError()
    if tickets > event["seats_available"]:
        raise NotEnoughSeatsError()

    booking = {
        "user_id": ObjectId(user.id),
        "event_id": event["_id"],
        "tickets": tickets,
        # The price is saved at booking time, so later price changes don't affect it.
        "total_price": event["ticket_price"] * tickets,
        "status": "confirmed",
        "booked_at": now,
    }
    db.events.update_one(
        {"_id": event["_id"]}, {"$inc": {"seats_available": -tickets}}
    )
    db.bookings.insert_one(booking)  # MongoDB adds the "_id" to this dict.
    return to_booking_response(booking)

The changes are the new now variable (used by the check and the booking time, so both see the same moment), the date check, and "booked_at": now.

Run:

powershell
pytest

You should see 68 passed.

Commit and push:

powershell
git add .
git commit -m "feat: refuse bookings for events that have already started" -m "GREEN: book_tickets raises EventAlreadyStartedError when the event's start time is not in the future, before anything is written, and the central handler turns it into a 409 'Event has already started'. A missing event, a malformed id and simultaneous bookings are not handled yet. Used an AI assistant to write the check and error." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The assignment says an event whose date and time have passed can't be booked. I treat an event that starts exactly now as started, so the booking window closes at the start time."
"The date check comes before the seats check. A past event is unbookable whatever its seats are, so the client gets the more fundamental reason first."
"I read the clock once and use it for both the check and the booking time. Two separate calls could disagree by a few milliseconds."
"This works with timezone-aware dates, because the MongoDB client was set up with tz_aware=True in an earlier step. Comparing a naive date with an aware one would crash."

Run pytest, and when you see 68 passed, say "next". The Refactor step is a quick look. After that come the booking cases for an event that doesn't exist and for a malformed id. Both currently crash with a 500, and both will use the shared to_object_id helper.

next

Step 56: REFACTOR, nothing needed

book_tickets reads top to bottom: find the event, check the date, check the seats, build the booking, use up the seats, save. The two checks are two lines each with clear errors. Pulling them into helpers would hide the rules that the assignment lists, and there is no duplication yet. There is no refactor commit this time. Make sure your Green commit is pushed.

Step 57: RED, booking an event that doesn't exist

Right now the booking service looks the event up and then crashes on event["starts_at"] when nothing is found. A real user would get a 500 for what is really "that event isn't there". We want the same clean 404 Event not found as update and delete.

The test uses a well-formed id that no event has. A badly formed id like abc is a different crash, and it gets its own test next.

Add this import at the top of backend\tests\test_bookings_create.py:

python
from bson import ObjectId

Then add this to the end of the file:

python
def test_booking_a_missing_event_returns_404(client, db, user_headers):
    missing_id = ObjectId()  # a valid id that no event has

    response = client.post(
        f"/api/events/{missing_id}/book", json={"tickets": 1}, headers=user_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"
    assert db.bookings.count_documents({}) == 0

Run:

powershell
pytest

You should see 1 failed, 68 passed. The failure is a crash, not an assert line:

TypeError: 'NoneType' object is not subscriptable

That is the correct red. It is the same kind of failure as the missing event on update.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for booking an event that does not exist" -m "RED: booking with a well-formed id that no event has should return 404 'Event not found' and store no booking. It fails because the service crashes when the event lookup finds nothing. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"A booking needs an event. If the event isn't there, that is the caller's mistake, so it must be a 404 and not a 500."
"I reuse the exact message Event not found, so the frontend handles a missing event the same way on every route."
"The test also checks that no booking was stored. A refused request must leave nothing behind."
"I use a well-formed id from ObjectId(), which is guaranteed not to exist. That keeps this test about one thing, and the malformed id gets its own test."

Run pytest, confirm 1 failed, 68 passed with the TypeError, and say "next" for Step 57 GREEN. It reuses EventNotFoundError, so the central handler already knows the 404.

next

Making the booking service raise a not-found error.
Step 57: GREEN, return 404 for a missing event

EventNotFoundError already exists and the central handler already maps it to a 404, so this step is one import and one if in the booking service. Nothing else changes.

In backend\app\services\booking_service.py, change the errors import line to:

python
from app.errors import (
    EventAlreadyStartedError,
    EventNotFoundError,
    NotEnoughSeatsError,
)

Then replace only the book_tickets function:

python
def book_tickets(
    db: Database, event_id: str, user: UserResponse, tickets: int
) -> BookingResponse:
    """Book tickets for a user, use up the seats and return the booking."""
    event = db.events.find_one({"_id": ObjectId(event_id)})
    if event is None:
        raise EventNotFoundError()

    now = datetime.now(timezone.utc)

    if event["starts_at"] <= now:
        raise EventAlreadyStartedError()
    if tickets > event["seats_available"]:
        raise NotEnoughSeatsError()

    booking = {
        "user_id": ObjectId(user.id),
        "event_id": event["_id"],
        "tickets": tickets,
        # The price is saved at booking time, so later price changes don't affect it.
        "total_price": event["ticket_price"] * tickets,
        "status": "confirmed",
        "booked_at": now,
    }
    db.events.update_one(
        {"_id": event["_id"]}, {"$inc": {"seats_available": -tickets}}
    )
    db.bookings.insert_one(booking)  # MongoDB adds the "_id" to this dict.
    return to_booking_response(booking)

The new part is the if event is None: check. It comes first, because every later check reads the event.

Run:

powershell
pytest

You should see 69 passed.

Commit and push:

powershell
git add .
git commit -m "feat: return 404 when booking an event that does not exist" -m "GREEN: book_tickets raises EventNotFoundError when no event has the given id, before any other check, and the central handler turns it into a 404 'Event not found'. A malformed id and simultaneous bookings are not handled yet. Used an AI assistant to write the check." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The not-found check runs first, because the date check and the seats check both need the event. Checking in order of dependency means each check can trust what the one before it proved."
"I reused EventNotFoundError, so the 404 and its message came from the central handler with no new code. Update, delete and booking now answer a missing event identically."
"The check happens before anything is written, so a refused booking leaves nothing behind, and the test checks that."

Run pytest, and when you see 69 passed, say "next". The Refactor step is a quick look. After that comes the Red test for a malformed id like abc on booking. It currently crashes inside ObjectId(...), and the fix will use the shared to_object_id helper we built for update and delete.

next

Step 57: REFACTOR, nothing needed

The change from this cycle was one if at the top of book_tickets, and it reuses the error and the status mapping we already had. The function still reads in the order of its checks. There is no refactor commit this time. Make sure your Green commit is pushed.

Step 58: RED, a malformed event id on booking

A MongoDB id is a 24-character hex string. If someone books /api/events/abc/book, ObjectId("abc") raises an error, so the server crashes and a real user would get a 500. No event can have an id like that, so the honest answer is the same as for a missing event: 404 Event not found.

Add this to the end of backend\tests\test_bookings_create.py:

python
def test_booking_with_a_malformed_event_id_returns_404(client, db, user_headers):
    response = client.post(
        "/api/events/abc/book", json={"tickets": 1}, headers=user_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"
    assert db.bookings.count_documents({}) == 0

Run:

powershell
pytest

You should see 1 failed, 69 passed. The failure is a crash, like the malformed id on update:

bson.errors.InvalidId: 'abc' is not a valid ObjectId, it must be a 12-byte input or a 24-character hex string

That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for booking with a malformed event id" -m "RED: POST /api/events/abc/book should return 404 'Event not found' and store no booking, because no event can have an id that is not a valid MongoDB id. It fails because ObjectId raises an error that nothing catches. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Anyone can type anything into a URL, so a malformed id is a normal input from a client. It must never crash the server."
"I answer with the same 404 and the same message as for an id that doesn't exist, so a client can't learn how my ids are built."
"This is the third route with the same problem (update, delete and now booking), and the fix is already built. The shared to_object_id helper takes the error to raise, so booking only has to call it."
"I check that no booking was stored, because a refused request must leave nothing behind."

Run pytest, confirm 1 failed, 69 passed with InvalidId, and say "next" for Step 58 GREEN. It is a one-line change in the booking service.

next

Step 58: GREEN, treat a malformed event id as "not found"

It's a one-line change, because to_object_id already exists from the Step 52 refactor. The booking service calls it with EventNotFoundError, so a bad id gets the same 404 as an id that no event has.

In backend\app\services\booking_service.py, change the database import. Add this line at the top, with the other imports:

python
from app.database import to_object_id

Then replace only the book_tickets function:

python
def book_tickets(
    db: Database, event_id: str, user: UserResponse, tickets: int
) -> BookingResponse:
    """Book tickets for a user, use up the seats and return the booking."""
    event = db.events.find_one({"_id": to_object_id(event_id, EventNotFoundError)})
    if event is None:
        raise EventNotFoundError()

    now = datetime.now(timezone.utc)

    if event["starts_at"] <= now:
        raise EventAlreadyStartedError()
    if tickets > event["seats_available"]:
        raise NotEnoughSeatsError()

    booking = {
        "user_id": ObjectId(user.id),
        "event_id": event["_id"],
        "tickets": tickets,
        # The price is saved at booking time, so later price changes don't affect it.
        "total_price": event["ticket_price"] * tickets,
        "status": "confirmed",
        "booked_at": now,
    }
    db.events.update_one(
        {"_id": event["_id"]}, {"$inc": {"seats_available": -tickets}}
    )
    db.bookings.insert_one(booking)  # MongoDB adds the "_id" to this dict.
    return to_booking_response(booking)

The only change is the first line of the function: ObjectId(event_id) became to_object_id(event_id, EventNotFoundError). The ObjectId import is still used for the user id.

Run:

powershell
pytest

You should see 70 passed.

Commit and push:

powershell
git add .
git commit -m "fix: return 404 when booking with a malformed event id" -m "GREEN: book_tickets now converts the event id with the shared to_object_id helper, so an id like 'abc' raises EventNotFoundError and gets the same clean 404 as an id that no event has, instead of a crash. Simultaneous bookings are not handled yet. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"A malformed id and a missing id give the same answer, so a client can't learn anything about how my ids are built."
"The fix was one line, because I built the helper earlier with the error as a parameter. Update, delete and booking all use it, each with its own tests."
"That earlier refactor paid off. I moved the helper when I only suspected booking would need it, and the existing tests proved the move was safe."

Run pytest, and when you see 70 passed, say "next". The Refactor step is a quick look. After that comes the big remaining weakness in booking, which I've flagged a few times: the seat check and the seat update are separate steps, so two users booking the last seat at the same moment can both succeed. The Red test will simulate that race, and it will fail by showing the seats go negative.

next

Step 58: REFACTOR, nothing needed

The change from this cycle was one line: the raw ObjectId(event_id) became to_object_id(event_id, EventNotFoundError). Update, delete and booking now share one id rule, each with its own test. There is no refactor commit. Make sure your Green commit is pushed.

Step 59: RED, two bookings for the last seat

This is the weakness I've flagged several times. book_tickets first reads the seats, then checks them, then subtracts them. Two users can both read "1 seat left", both pass the check, and both subtract, so the event ends with -1 seats and two confirmed bookings.

We can't easily make two real requests collide, so the test simulates the race, as in the earlier race tests:

The database says 0 seats, as if another user had just taken the last one.
This request still reads an old copy that says 1 seat, so the check passes.
Only the write to the database can stop the booking now.

1. Add this function to the end of backend\tests\helpers.py. It needs no new imports:

python
@contextmanager
def event_read_shows_seats(seats: int):
    """Simulate a race: inside this block, reading an event shows an old seat count.

    Only the events collection is affected, so logging in still works.
    """
    real_find_one = Collection.find_one

    def stale_find_one(self, *args, **kwargs):
        document = real_find_one(self, *args, **kwargs)
        if self.name == "events" and document is not None:
            document = {**document, "seats_available": seats}
        return document

    with patch.object(Collection, "find_one", stale_find_one):
        yield

2. In backend\tests\test_bookings_create.py, change the helpers import line to:

python
from tests.helpers import event_read_shows_seats, make_event

3. Add this test to the end of the same file:

python
def test_booking_the_last_seat_twice_does_not_oversell(client, db, user_headers):
    # The database has no seats left, but this request still reads an old copy
    # that shows 1 seat, as if another booking had just taken the last one.
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=0)
    ).inserted_id

    with event_read_shows_seats(1):
        response = client.post(
            f"/api/events/{event_id}/book", json={"tickets": 1}, headers=user_headers
        )

    assert response.status_code == 409
    assert response.json()["detail"] == "Not enough seats available"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 0
    assert db.bookings.count_documents({}) == 0

The assertions on the database sit after the with block, so they read the real data and not the fake copy.

Run:

powershell
pytest

You should see 1 failed, 70 passed, with assert 201 == 409. The booking goes through, the seats go to -1, and a booking is stored. That is the correct red, and it shows the overselling bug is real.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for overselling the last seat" -m "RED: if a booking passes the seat check on an old copy of the event while the database already has no seats left, the request should still get 409 'Not enough seats available', leave the seats at 0 and store no booking. It fails because the seats are subtracted without checking the real count, so they go negative. The race is simulated by showing this request an old seat count. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Reading the seats, checking them, then subtracting is three steps. Between the read and the subtract, another request can take the seats. This is a race condition, and it is the classic bug of ticket systems: selling the same seat twice."
"I can't make two real requests collide in a test, so I simulate the exact moment it goes wrong: this request sees an old seat count. The database and the update are real, so the test proves the database write is the last line of defense."
"The test checks the seats in the real database, and that no booking was stored. An oversold event has negative seats, and a booking nobody can honor."
"The fix will make the database do the check and the subtraction in one atomic step, so no other request can get in between."

Run pytest, confirm 1 failed, 70 passed with 201 == 409, and say "next" for Step 59 GREEN. It changes one MongoDB call: the update will only succeed when enough seats really remain.

next

Step 59: GREEN, make the seat update atomic

The fix is one change to the database call. Before, we subtracted the seats blindly. Now the update carries its own condition: "subtract these tickets only if this many seats are still there". MongoDB checks the condition and does the subtraction as one indivisible step, so no other request can get in between. If nothing matched, the seats ran out and we refuse the booking.

The earlier read-and-compare check stays as the friendly first answer. The atomic update is the real guard.

In backend\app\services\booking_service.py, replace only the book_tickets function:

python
def book_tickets(
    db: Database, event_id: str, user: UserResponse, tickets: int
) -> BookingResponse:
    """Book tickets for a user, use up the seats and return the booking."""
    event = db.events.find_one({"_id": to_object_id(event_id, EventNotFoundError)})
    if event is None:
        raise EventNotFoundError()

    now = datetime.now(timezone.utc)

    if event["starts_at"] <= now:
        raise EventAlreadyStartedError()
    if tickets > event["seats_available"]:
        raise NotEnoughSeatsError()

    # The real guard. The seats are only subtracted if enough are still there,
    # and MongoDB does the check and the subtraction as one step.
    reserved = db.events.update_one(
        {"_id": event["_id"], "seats_available": {"$gte": tickets}},
        {"$inc": {"seats_available": -tickets}},
    )
    if reserved.matched_count == 0:
        raise NotEnoughSeatsError()

    booking = {
        "user_id": ObjectId(user.id),
        "event_id": event["_id"],
        "tickets": tickets,
        # The price is saved at booking time, so later price changes don't affect it.
        "total_price": event["ticket_price"] * tickets,
        "status": "confirmed",
        "booked_at": now,
    }
    db.bookings.insert_one(booking)  # MongoDB adds the "_id" to this dict.
    return to_booking_response(booking)

The changes: the update now has the "seats_available": {"$gte": tickets} condition, it comes before the booking is saved, and matched_count == 0 means "the condition failed". The booking is only saved after the seats are secured.

Run:

powershell
pytest

You should see 71 passed. The exact-seats test from earlier still passes, because $gte includes the edge.

Commit and push:

powershell
git add .
git commit -m "fix: reserve seats atomically so the last seat cannot be oversold" -m "GREEN: book_tickets now subtracts the seats with an update that only matches while enough seats remain, and refuses the booking with NotEnoughSeatsError when it matched nothing. The booking is saved only after the seats are secured. The earlier read-and-compare check stays as the friendly first answer. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The bug was a gap between 'check the seats' and 'subtract the seats'. I closed it by putting the check inside the subtraction. MongoDB applies a single update to a single document atomically, so two requests for the last seat can't both win."
"The order matters: I secure the seats first and save the booking second. If I saved the booking first and the seats ran out, I would have a confirmed booking nobody can honor."
"I kept the early check because it gives a friendly answer without touching the database in the common case, and the atomic update is the final guard. It's the same two-layer idea as the unique email and event code."
"A limitation I'm aware of: if saving the booking failed after the seats were taken, those seats would be lost. The proper fix is a database transaction, which needs MongoDB to run as a replica set. For this kata I note it in the README as a known trade-off."

Run pytest, and when you see 71 passed, say "next". The Refactor step is a quick look. After that comes the next route from the assignment: GET /api/bookings/me, so users can see their own bookings. The first Red test is a user who has made a booking and sees it in the list.

next

Step 59: REFACTOR, name the seat reservation

book_tickets now has two jobs mixed together. One is the story of a booking: find the event, check it, reserve the seats, save. The other is a MongoDB detail: "subtract the seats only if enough remain". We give the detail its own name, so the story reads cleanly. Cancellation will also move seats around, so the seat logic now has a home.

Replace backend\app\services\booking_service.py:

python
from datetime import datetime, timezone

from bson import ObjectId
from pymongo.database import Database

from app.database import to_object_id
from app.errors import (
    EventAlreadyStartedError,
    EventNotFoundError,
    NotEnoughSeatsError,
)
from app.schemas import BookingResponse, UserResponse


def book_tickets(
    db: Database, event_id: str, user: UserResponse, tickets: int
) -> BookingResponse:
    """Book tickets for a user, use up the seats and return the booking."""
    event = db.events.find_one({"_id": to_object_id(event_id, EventNotFoundError)})
    if event is None:
        raise EventNotFoundError()

    now = datetime.now(timezone.utc)

    if event["starts_at"] <= now:
        raise EventAlreadyStartedError()
    if tickets > event["seats_available"]:
        raise NotEnoughSeatsError()

    _reserve_seats(db, event["_id"], tickets)

    booking = {
        "user_id": ObjectId(user.id),
        "event_id": event["_id"],
        "tickets": tickets,
        # The price is saved at booking time, so later price changes don't affect it.
        "total_price": event["ticket_price"] * tickets,
        "status": "confirmed",
        "booked_at": now,
    }
    db.bookings.insert_one(booking)  # MongoDB adds the "_id" to this dict.
    return to_booking_response(booking)


def to_booking_response(booking: dict) -> BookingResponse:
    """Turn a stored booking document into the details we send out."""
    return BookingResponse(
        id=str(booking["_id"]),
        event_id=str(booking["event_id"]),
        user_id=str(booking["user_id"]),
        tickets=booking["tickets"],
        total_price=booking["total_price"],
        status=booking["status"],
        booked_at=booking["booked_at"],
    )


def _reserve_seats(db: Database, event_id: ObjectId, tickets: int) -> None:
    """Take the seats, or raise if they ran out. This is the real guard."""
    # The seats are only subtracted if enough are still there, and MongoDB
    # does the check and the subtraction as one step.
    reserved = db.events.update_one(
        {"_id": event_id, "seats_available": {"$gte": tickets}},
        {"$inc": {"seats_available": -tickets}},
    )
    if reserved.matched_count == 0:
        raise NotEnoughSeatsError()

Don't touch the tests. Run:

powershell
pytest

You must still see 71 passed. The race test from the last step guards the helper.

powershell
git add .
git commit -m "refactor: move the atomic seat reservation into its own helper" -m "REFACTOR: book_tickets mixed the story of a booking with a MongoDB detail, so the atomic 'subtract seats only if enough remain' update now lives in _reserve_seats. Behavior is unchanged and all tests still pass, including the overselling test. Used an AI assistant to suggest the helper." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview: "The booking function now reads like the business rules: find, check the date, check the seats, reserve, save. The tricky atomic part has a name and a comment, and the race test proves it still works."

Step 60: RED, a user sees their own bookings

Now GET /api/bookings/me from the assignment. The first test is the happy path: a user who has one booking sees it in the list. To keep the test about listing only, the booking is inserted straight into the database. Booking itself already has its own tests.

1. Replace backend\tests\helpers.py (the whole file, so nothing is missed):

python
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from bson import ObjectId
from pymongo.collection import Collection


def make_event(code: str, starts_in: timedelta, **overrides) -> dict:
    """A stored event document that starts the given time from now.

    Pass keyword arguments such as name="Jazz Night" to change any field.
    """
    event = {
        "code": code,
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "starts_at": datetime.now(timezone.utc) + starts_in,
        "ticket_price": 499.0,
        "seats_available": 100,
    }
    return {**event, **overrides}


def make_booking(user_id: str, event_id: ObjectId, **overrides) -> dict:
    """A stored booking document for the given user and event.

    Pass keyword arguments such as tickets=3 to change any field.
    """
    booking = {
        "user_id": ObjectId(user_id),
        "event_id": event_id,
        "tickets": 2,
        "total_price": 1000.0,
        "status": "confirmed",
        "booked_at": datetime.now(timezone.utc),
    }
    return {**booking, **overrides}


@contextmanager
def event_code_check_blind():
    """Simulate a race: inside this block, looking up an event finds nothing.

    Only the events collection is affected, so logging in still works.
    """
    real_find_one = Collection.find_one

    def find_one_blind_to_events(self, *args, **kwargs):
        if self.name == "events":
            return None
        return real_find_one(self, *args, **kwargs)

    with patch.object(Collection, "find_one", find_one_blind_to_events):
        yield


@contextmanager
def event_read_shows_seats(seats: int):
    """Simulate a race: inside this block, reading an event shows an old seat count.

    Only the events collection is affected, so logging in still works.
    """
    real_find_one = Collection.find_one

    def stale_find_one(self, *args, **kwargs):
        document = real_find_one(self, *args, **kwargs)
        if self.name == "events" and document is not None:
            document = {**document, "seats_available": seats}
        return document

    with patch.object(Collection, "find_one", stale_find_one):
        yield

2. Create backend\tests\test_bookings_list.py:

python
from datetime import timedelta

from tests.helpers import make_booking, make_event


def test_user_sees_their_own_booking(client, db, user_headers):
    me = client.get("/api/auth/me", headers=user_headers).json()
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id
    db.bookings.insert_one(make_booking(me["id"], event_id))

    response = client.get("/api/bookings/me", headers=user_headers)

    assert response.status_code == 200
    bookings = response.json()
    assert len(bookings) == 1
    assert bookings[0]["event_id"] == str(event_id)
    assert bookings[0]["user_id"] == me["id"]
    assert bookings[0]["tickets"] == 2
    assert bookings[0]["total_price"] == 1000.0
    assert bookings[0]["status"] == "confirmed"

Run:

powershell
pytest

You should see 1 failed, 71 passed, with assert 404 == 200. The route /api/bookings/me doesn't exist yet. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for listing the logged-in user's bookings" -m "RED: GET /api/bookings/me should return the logged-in user's booking with its event, user, ticket count, total price and status. The booking is inserted straight into the test database so the test is only about listing. It fails with 404 because the route does not exist yet. Added a make_booking test helper. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"I insert the booking directly instead of booking through the API, so this test fails only when listing breaks. Booking already has its own tests."
"The user id comes from /me, so the test proves the list is matched to the logged-in person."
"This is the happy path only. Two more rules get their own failing tests: a user must not see other people's bookings, and the order of the list."
"The route's path is /api/bookings/me, not /api/events/..., so it lives in its own router file, and I'll create that in the Green step."

Run pytest, confirm 1 failed, 71 passed with 404 == 200, and say "next" for Step 60 GREEN. It adds a bookings router and a service function that finds the logged-in user's bookings.

next

Step 60: GREEN, list the user's own bookings

We add a service function and a new bookings router, and register it in the app.

I'm making one choice that goes slightly beyond the test. The function filters by the logged-in user's id, even though the single-booking test would also pass if it returned every booking. Returning other people's bookings, even for one commit, would leak private data, so I don't write that version. The next step adds a test that proves the filter.

1. In backend\app\services\booking_service.py, add this function right after book_tickets:

python
def list_user_bookings(db: Database, user: UserResponse) -> list[BookingResponse]:
    """Return the bookings made by this user."""
    cursor = db.bookings.find({"user_id": ObjectId(user.id)})
    return [to_booking_response(booking) for booking in cursor]

2. Create backend\app\routers\bookings.py:

python
from fastapi import APIRouter, Depends
from pymongo.database import Database

from app.database import get_db
from app.dependencies import get_current_user
from app.schemas import BookingResponse, UserResponse
from app.services import booking_service

router = APIRouter(prefix="/api/bookings", tags=["bookings"])


@router.get("/me", response_model=list[BookingResponse])
def my_bookings(
    current_user: UserResponse = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    """List the bookings of the logged-in user."""
    return booking_service.list_user_bookings(db, current_user)

3. Replace backend\app\main.py:

python
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import ensure_indexes, get_db
from app.error_handlers import register_error_handlers
from app.routers import auth, bookings, events, health


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Run setup once when the server starts."""
    ensure_indexes(get_db())
    yield


def create_app() -> FastAPI:
    """Build the FastAPI application and register all routers."""
    application = FastAPI(title="Event Ticket Booking API", lifespan=lifespan)
    register_error_handlers(application)
    application.include_router(health.router)
    application.include_router(auth.router)
    application.include_router(events.router)
    application.include_router(bookings.router)
    return application


app = create_app()

Run:

powershell
pytest

You should see 72 passed.

Commit and push:

powershell
git add .
git commit -m "feat: add GET /api/bookings/me to list the user's own bookings" -m "GREEN: a new bookings router returns the bookings that belong to the logged-in user, found by user id. Ordering and a test that other users' bookings stay hidden will follow. Used an AI assistant to write the service function and router." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The user comes from the token, so there's no user id in the URL for a client to change. /me means 'mine', and nobody can ask for someone else's bookings by editing the address."
"Bookings got their own router file, because the path is /api/bookings/.... The cancel route will live there too."
"I wrote the filter by user even though the first test alone didn't demand it, because returning everyone's bookings, even briefly, is a privacy leak. I'm honest about that, and I add a test right after to prove the filter works."
"The route reuses to_booking_response, the same mapper as booking, so both routes send the same shape."

Run pytest, and when you see 72 passed, say "next". The Refactor step is a quick look. After that come two characterization tests: that a user does not see other people's bookings (with a break-it-on-purpose check, since it's a privacy rule), and that the list requires a login.

next

Step 60: REFACTOR, nothing needed

list_user_bookings is one query and one mapper, and the router is thin. Both reuse code that already exists. There is no refactor commit. Make sure your Green commit is pushed.

Step 61: lock in the privacy rules of the booking list

As promised, these tests pass immediately. The code already filters by the logged-in user and already requires a login. They are characterization tests that pin down the most important rule of this route: a user must never see someone else's bookings.

Add this to the end of backend\tests\test_bookings_list.py:

python
def test_user_does_not_see_other_users_bookings(client, db, user_headers):
    me = client.get("/api/auth/me", headers=user_headers).json()
    other = client.post(
        "/api/auth/register",
        json={"name": "Ravi", "email": "ravi@example.com", "password": "Secret123"},
    ).json()
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id
    db.bookings.insert_one(make_booking(me["id"], event_id, tickets=1))
    db.bookings.insert_one(make_booking(other["id"], event_id, tickets=3))

    response = client.get("/api/bookings/me", headers=user_headers)

    assert response.status_code == 200
    bookings = response.json()
    assert [booking["tickets"] for booking in bookings] == [1]
    assert all(booking["user_id"] == me["id"] for booking in bookings)


def test_user_with_no_bookings_gets_an_empty_list(client, user_headers):
    response = client.get("/api/bookings/me", headers=user_headers)

    assert response.status_code == 200
    assert response.json() == []


def test_listing_bookings_requires_a_login(client):
    response = client.get("/api/bookings/me")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"

The two bookings have different ticket counts (1 and 3), so the test can tell them apart. Both bookings are for the same event, so the only difference between them is the owner.

Run:

powershell
pytest

You should see 75 passed.

Prove the privacy test can fail

Your Green commit is in, so you can safely break things. In backend\app\services\booking_service.py, inside list_user_bookings, change the query so it ignores the user:

python
    cursor = db.bookings.find({})

Run pytest. The other-users test must fail, because the list now contains both bookings ([1, 3] == [1]). The earlier single-booking test still passes, which shows why that test alone wasn't enough. Then undo:

powershell
git restore app\services\booking_service.py
pytest

You must be back to 75 passed.

powershell
git add .
git commit -m "test: lock in that users only see their own bookings" -m "Characterization tests: they pass immediately because the list is already filtered by the logged-in user and the route already requires a login. They cover another user's booking staying hidden, an empty list for a user with no bookings, and 401 without a token. Verified the privacy test can fail by temporarily removing the user filter, then reverting. Used an AI assistant to write the tests." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Showing someone else's bookings is a privacy leak, so I wrote a test for it. It has two users and two bookings, and it expects exactly one back."
"My first list test had one booking and one user, so a version that returned every booking would have passed it. When I broke the filter on purpose, only the new test failed. That is why the new test exists."
"The ticket counts 1 and 3 make the two bookings distinguishable, and I also check the user id on every booking returned."
"An empty list is a normal answer and not an error. The test pins that the API returns [] with a 200."
What's next

The list works, but its order is whatever MongoDB returns. A user wants to see the most recent booking first. The Red test will store two bookings in the wrong order and expect the newest on top.

Say "next" when you see 75 passed again.

next

Before this step, check that pytest shows 75 passed after the revert. Then continue.

Step 62: RED, newest booking first

The assignment doesn't specify an order for "My Bookings", so this is a product decision: a user wants to see the most recent booking at the top, the way order histories work. I'll write the decision in the commit message.

The test stores three bookings in a mixed-up order: the oldest first, then the newest, then the middle one. MongoDB returns documents in the order they were saved, so only a real sort can give the expected order. Each booking has a different ticket count so we can tell them apart.

First change the import at the top of backend\tests\test_bookings_list.py:

python
from datetime import datetime, timedelta, timezone

Then add this test to the end of the file:

python
def test_bookings_are_listed_newest_first(client, db, user_headers):
    me = client.get("/api/auth/me", headers=user_headers).json()
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id
    now = datetime.now(timezone.utc)
    # Saved in a mixed-up order: oldest, newest, then the one in between.
    for tickets, age in [(1, timedelta(days=3)), (2, timedelta(days=1)), (3, timedelta(days=2))]:
        db.bookings.insert_one(
            make_booking(me["id"], event_id, tickets=tickets, booked_at=now - age)
        )

    response = client.get("/api/bookings/me", headers=user_headers)

    assert response.status_code == 200
    assert [booking["tickets"] for booking in response.json()] == [2, 3, 1]

The booking made 1 day ago has 2 tickets, the one from 2 days ago has 3, and the one from 3 days ago has 1. Newest first therefore means [2, 3, 1].

Run:

powershell
pytest

You should see 1 failed, 75 passed, with the wrong order in the message:

assert [1, 2, 3] == [2, 3, 1]

That is the correct red. The bookings come back in the order they were saved.

Commit and push:

powershell
git add .
git commit -m "test: add failing test that bookings are listed newest first" -m "RED: GET /api/bookings/me should return the user's bookings ordered by booking time, most recent first. It fails because bookings come back in the order they were stored. The test saves three bookings in a mixed-up order so only a real sort can pass. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The assignment doesn't say how 'My Bookings' is ordered, so I made a product decision: the most recent booking first, like any order history. I wrote the decision down in the commit message."
"I saved the bookings out of order on purpose. If I had saved them oldest to newest, MongoDB's natural order would have matched the wrong expectation by accident. With the order mixed up, only a real sort passes."
"Each booking has a different ticket count, so the exact order is visible in the assertion, and a wrong order shows up as a readable list."
"The events list sorts soonest first, and the bookings list sorts newest first. They differ on purpose, because upcoming events are about the future and a booking history is about the past."

Run pytest, confirm 1 failed, 75 passed with [1, 2, 3] == [2, 3, 1], and say "next" for Step 62 GREEN. It's a one-line change in the booking service.

next

Updating the booking list query to sort by date.
Step 62: GREEN, sort bookings newest first

It's a one-line change. In backend\app\services\booking_service.py, add this import at the top, with the other imports:

python
from pymongo import DESCENDING

Then replace only the list_user_bookings function:

python
def list_user_bookings(db: Database, user: UserResponse) -> list[BookingResponse]:
    """Return the bookings made by this user, most recent first."""
    cursor = db.bookings.find({"user_id": ObjectId(user.id)}).sort(
        "booked_at", DESCENDING
    )
    return [to_booking_response(booking) for booking in cursor]

The new part is .sort("booked_at", DESCENDING). Descending order puts the latest booking time first.

Run:

powershell
pytest

You should see 76 passed.

Commit and push:

powershell
git add .
git commit -m "feat: list bookings newest first" -m "GREEN: GET /api/bookings/me now sorts the user's bookings by booking time in descending order, so the most recent booking is at the top. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The database does the sorting, not Python. The filter by user and the sort are in the same query, so only this user's bookings are read and ordered."
"I sort by the booking time I saved when the booking was made, so the order can't be changed by editing anything else."
"The privacy test from last time still passes, so I know the sort didn't break the 'only my bookings' rule. That is the point of keeping those tests."
"With a large booking history, this query would want an index on user_id and booked_at. For this kata the data is small, so I left it out and I can explain the trade-off."

Run pytest, and when you see 76 passed, say "next". The Refactor step is a quick look, and I expect nothing to change. After that comes the last route from the assignment's booking section: cancelling a booking, POST /api/bookings/:id/cancel. The first Red test is a user cancelling their own booking: the response shows the status cancelled, and the tickets go back to the event's seats.

next

Step 62: REFACTOR, nothing needed

The change from this cycle was one .sort(...) call in the query. list_user_bookings is still a filter, a sort and a mapper. There is no refactor commit. Make sure your Green commit is pushed.

Step 63: RED, a user cancels their own booking

The last booking route from the assignment is POST /api/bookings/:id/cancel. The assignment's cancellation rules are:

Only the user who made the booking can cancel it.
Only before the event starts.
Cancelling marks the booking as cancelled and returns its tickets to the seats available.
A booking can't be cancelled twice.

We build them one at a time, starting with the happy path. The test stores an event with 8 seats and a booking of 2 tickets directly in the database, so the test is only about cancelling. After the cancel, three things must be true: the response shows the status cancelled, the stored booking says cancelled, and the event has its 10 seats back.

Create backend\tests\test_bookings_cancel.py:

python
from datetime import timedelta

from tests.helpers import make_booking, make_event


def test_user_can_cancel_their_own_booking(client, db, user_headers):
    me = client.get("/api/auth/me", headers=user_headers).json()
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=8)
    ).inserted_id
    booking_id = db.bookings.insert_one(
        make_booking(me["id"], event_id, tickets=2)
    ).inserted_id

    response = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == str(booking_id)
    assert body["status"] == "cancelled"
    assert db.bookings.find_one({"_id": booking_id})["status"] == "cancelled"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 10

Run:

powershell
pytest

You should see 1 failed, 76 passed, with assert 404 == 200. The route POST /api/bookings/{id}/cancel doesn't exist yet. That is the correct red.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for cancelling your own booking" -m "RED: POST /api/bookings/{id}/cancel by the user who made the booking should return 200 with the booking marked cancelled, store the cancelled status and return the booking's tickets to the event's seats. It fails with 404 because the cancel route does not exist yet. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The test checks three things, as the assignment describes: the response says cancelled, the stored booking says cancelled, and the seats come back. The seats are the part that's easy to forget, because a booking that is cancelled but still holds seats would block other customers."
"The event had 8 seats and the booking was for 2, so getting back to exactly 10 proves the right number of seats was returned. A test where the numbers were 0 or 1 could pass by accident."
"I insert the booking directly so the test only fails when cancelling breaks. Booking already has its own tests."
"The assignment's other cancellation rules each get their own failing test: someone else's booking, an event that has started, and cancelling twice."

Run pytest, confirm 1 failed, 76 passed with 404 == 200, and say "next" for Step 63 GREEN. It adds a cancel_booking service function and the route. I'll keep it to what this test needs.

next

Step 63: GREEN, cancel the booking and give the seats back

We write only what the test needs: a service function that marks the booking cancelled and returns its tickets to the event, and a route that calls it.

I look the booking up by its id and the logged-in user's id, the same privacy choice as the booking list. A version where anyone can cancel anyone's booking would be a security hole, even for one commit. The cases where nothing matches are not handled yet and get their own failing tests.

1. In backend\app\services\booking_service.py, change the pymongo import line to:

python
from pymongo import DESCENDING, ReturnDocument

Then add this function right after list_user_bookings:

python
def cancel_booking(
    db: Database, booking_id: str, user: UserResponse
) -> BookingResponse:
    """Cancel one of the user's bookings and give its tickets back to the event."""
    cancelled = db.bookings.find_one_and_update(
        {"_id": ObjectId(booking_id), "user_id": ObjectId(user.id)},
        {"$set": {"status": "cancelled"}},
        return_document=ReturnDocument.AFTER,
    )
    db.events.update_one(
        {"_id": cancelled["event_id"]},
        {"$inc": {"seats_available": cancelled["tickets"]}},
    )
    return to_booking_response(cancelled)

2. In backend\app\routers\bookings.py, add this route at the end of the file:

python
@router.post("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: str,
    current_user: UserResponse = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    """Cancel one of the logged-in user's bookings."""
    return booking_service.cancel_booking(db, booking_id, current_user)

Run:

powershell
pytest

You should see 77 passed.

Commit and push:

powershell
git add .
git commit -m "feat: let a user cancel their own booking" -m "GREEN: POST /api/bookings/{id}/cancel marks the user's booking as cancelled and returns its tickets to the event's seats. The booking is found by its id and the logged-in user's id. A missing booking, someone else's booking, an event that has started and cancelling twice are not handled yet and will be driven by the next tests. Until the double-cancel test exists, cancelling twice would return the seats twice. Used an AI assistant to write the service function and route." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"find_one_and_update changes the status and hands back the updated booking in one database call. The filter has two parts, the booking id and the user id, so a user can only ever touch their own bookings."
"$inc with the booking's own ticket count puts exactly those seats back. It's the mirror of booking, where the same operator took them away."
"I'm open about what's missing, and the commit message says it. If someone cancels twice, the seats would be returned twice, so the event would end up with more seats than it really has. That is the most dangerous gap, and the double-cancel rule is one of the next tests. Until then, don't use this version for anything real."
"A missing booking, or someone else's booking, currently crashes with a 500. A clean 404 is next."

Run pytest, and when you see 77 passed, say "next". The Refactor step is a quick look. After that comes the Red test for someone else's booking: when a user tries to cancel a booking that belongs to another user, the answer should be a clean 404 Booking not found. I'll use 404 and not 403, so a client can't find out which booking ids exist. The seats and the booking must stay untouched.

next

Step 63: REFACTOR, nothing needed

cancel_booking is one update, one seat return and one mapper. It reads in order, and nothing in it repeats. The raw ObjectId(booking_id) will be replaced by the shared to_object_id when the malformed-id test arrives, so that change will have a test behind it. There is no refactor commit this time. Make sure your Green commit is pushed.

Step 64: RED, a user can't cancel someone else's booking

The assignment says only the user who made a booking can cancel it. The test registers a second user, stores a booking that belongs to them, and lets the first user try to cancel it.

I'm using 404 and not 403, with the message Booking not found. A 403 would tell a stranger that the booking id exists. A 404 gives the same answer as for an id that doesn't exist, so a client learns nothing.

The test also checks that the booking stays confirmed and that the event's seats didn't change.

Add this to the end of backend\tests\test_bookings_cancel.py:

python
def test_user_cannot_cancel_someone_elses_booking(client, db, user_headers):
    other = client.post(
        "/api/auth/register",
        json={"name": "Ravi", "email": "ravi@example.com", "password": "Secret123"},
    ).json()
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=8)
    ).inserted_id
    booking_id = db.bookings.insert_one(
        make_booking(other["id"], event_id, tickets=2)
    ).inserted_id

    response = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Booking not found"
    assert db.bookings.find_one({"_id": booking_id})["status"] == "confirmed"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 8

Run:

powershell
pytest

You should see 1 failed, 77 passed. The failure is a crash, not an assert line:

TypeError: 'NoneType' object is not subscriptable

That is the correct red. The filter on the user id correctly finds nothing, so the booking is safe, but the code then crashes on the empty result and a real user would get a 500. It is the same kind of failure as the missing event on booking.

Commit and push:

powershell
git add .
git commit -m "test: add failing test that a user cannot cancel someone else's booking" -m "RED: cancelling a booking that belongs to another user should return 404 'Booking not found', leave the booking confirmed and leave the event's seats unchanged. A 404 is used instead of 403 so a client cannot find out which booking ids exist. It fails because the service crashes when no booking matches the id and user. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"This is the assignment's rule 'only the user who made it can cancel'. The check is part of the query: the booking must match the id and the logged-in user. Someone else's booking simply isn't found."
"I answer 404, not 403. With a 403, anyone could try ids and learn which bookings exist. With a 404, a booking that is someone else's looks the same as one that doesn't exist."
"The test checks that the booking stays confirmed and the seats don't change. A refused cancel must not give seats back, or one user could free seats for another user's booking."
"The crash is a good sign about the design: the privacy filter already works, and only the empty-result handling is missing."

Run pytest, confirm 1 failed, 77 passed with the TypeError, and say "next" for Step 64 GREEN. It adds a BookingNotFoundError and one check. I'll also handle the double-cancel gap soon, since it's the most dangerous remaining bug.

next

Step 64: GREEN, return 404 when no booking matches

Same pattern as every business error: one error class, one line in the status table, and one check in the service.

1. Add this to the end of backend\app\errors.py:

python
class BookingNotFoundError(DomainError):
    """Raised when a booking is not found for the user who asked for it."""

    message = "Booking not found"

2. Replace backend\app\error_handlers.py:

python
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.errors import (
    AdminRequiredError,
    BookingNotFoundError,
    DomainError,
    EmailAlreadyRegisteredError,
    EventAlreadyStartedError,
    EventCodeAlreadyExistsError,
    EventNotFoundError,
    InvalidCredentialsError,
    NotAuthenticatedError,
    NotEnoughSeatsError,
)

# Which HTTP status each business error should produce.
STATUS_BY_ERROR: dict[type[DomainError], int] = {
    EmailAlreadyRegisteredError: status.HTTP_409_CONFLICT,
    EventCodeAlreadyExistsError: status.HTTP_409_CONFLICT,
    NotEnoughSeatsError: status.HTTP_409_CONFLICT,
    EventAlreadyStartedError: status.HTTP_409_CONFLICT,
    EventNotFoundError: status.HTTP_404_NOT_FOUND,
    BookingNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidCredentialsError: status.HTTP_401_UNAUTHORIZED,
    NotAuthenticatedError: status.HTTP_401_UNAUTHORIZED,
    AdminRequiredError: status.HTTP_403_FORBIDDEN,
}


def register_error_handlers(application: FastAPI) -> None:
    """Turn business errors raised anywhere in the app into clean JSON responses."""

    @application.exception_handler(DomainError)
    async def handle_domain_error(request: Request, error: DomainError):
        code = STATUS_BY_ERROR.get(type(error), status.HTTP_400_BAD_REQUEST)
        return JSONResponse(status_code=code, content={"detail": error.message})

3. In backend\app\services\booking_service.py, change the errors import to:

python
from app.errors import (
    BookingNotFoundError,
    EventAlreadyStartedError,
    EventNotFoundError,
    NotEnoughSeatsError,
)

Then replace only the cancel_booking function:

python
def cancel_booking(
    db: Database, booking_id: str, user: UserResponse
) -> BookingResponse:
    """Cancel one of the user's bookings and give its tickets back to the event."""
    cancelled = db.bookings.find_one_and_update(
        {"_id": ObjectId(booking_id), "user_id": ObjectId(user.id)},
        {"$set": {"status": "cancelled"}},
        return_document=ReturnDocument.AFTER,
    )
    if cancelled is None:
        raise BookingNotFoundError()

    db.events.update_one(
        {"_id": cancelled["event_id"]},
        {"$inc": {"seats_available": cancelled["tickets"]}},
    )
    return to_booking_response(cancelled)

The check comes before the seats are touched, so a refused cancel gives no seats back.

Run:

powershell
pytest

You should see 78 passed.

Commit and push:

powershell
git add .
git commit -m "feat: return 404 when cancelling a booking that is not the user's" -m "GREEN: cancel_booking raises BookingNotFoundError when no booking matches the id and the logged-in user, before any seats are returned, and the central handler turns it into a 404 'Booking not found'. Cancelling twice, an event that has started and a malformed id are not handled yet. Used an AI assistant to write the error and the check." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"Someone else's booking and a booking that doesn't exist both raise the same error, so the client sees the same 404 for both. That covers the privacy rule with no extra code."
"The check runs before the seats are returned. If it ran after, a stranger could free seats on someone else's booking."
"Adding the rule took one error class, one line in the status table and one if, like every other rule."

Note before the next step: the dangerous gap from last time is still open. Cancelling the same booking twice returns the seats twice, so an event can end up with more seats than it really has. It is the next failing test, ahead of the event-started rule, because it can corrupt data.

Run pytest, and when you see 78 passed, say "next". The Refactor step is a quick look, and then the Red test is cancelling a booking that is already cancelled: it must be refused with a clear error, and the seats must not change.

next

Step 64: REFACTOR, nothing needed

The change from this cycle was one error class, one line in the status table and one if. cancel_booking still reads in order: find and mark, check, return the seats, map. The raw ObjectId(booking_id) will be replaced by the shared to_object_id when the malformed-id test arrives. There is no refactor commit this time. Make sure your Green commit is pushed.

Step 65: RED, cancelling the same booking twice

This is the dangerous gap I flagged. Right now every cancel puts the tickets back, even for a booking that is already cancelled. Cancel twice and the event gets the seats twice, so it ends up with more seats than it really has, and later people can book seats that don't exist.

The assignment says a booking can't be cancelled twice. I'll answer 409 Conflict with the message Booking is already cancelled, because the request is fine but conflicts with the booking's current state.

The test makes two real cancel requests through the API. The event starts with 8 seats and the booking is for 2, so after the first cancel the event has 10 seats, and after the second (refused) cancel it must still have 10, not 12.

Add this to the end of backend\tests\test_bookings_cancel.py:

python
def test_cancelling_a_booking_twice_is_rejected(client, db, user_headers):
    me = client.get("/api/auth/me", headers=user_headers).json()
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=8)
    ).inserted_id
    booking_id = db.bookings.insert_one(
        make_booking(me["id"], event_id, tickets=2)
    ).inserted_id

    first = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)
    second = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)

    assert first.status_code == 200
    assert second.status_code == 409
    assert second.json()["detail"] == "Booking is already cancelled"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 10

Run:

powershell
pytest

You should see 1 failed, 78 passed, with:

assert 200 == 409

That is the correct red. The second cancel succeeds, and if you stop the test right before the last line, the event would have 12 seats. The bug is real.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for cancelling a booking twice" -m "RED: cancelling a booking that is already cancelled should return 409 'Booking is already cancelled' and must not return its tickets to the event a second time. It fails because the second cancel succeeds and gives the seats back again, so the event would end up with more seats than it really has. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The assignment says a booking cannot be cancelled twice. The real danger isn't the status, it's the seats: each extra cancel would return the seats again and invent seats that don't exist, so people could book tickets the venue doesn't have."
"The test makes both requests through the real API and checks the seat count at the end. 8 seats, a booking of 2, and exactly 10 afterwards proves the seats came back only once."
"I chose 409, because the request is valid but conflicts with the booking's current state, the same reasoning as the seats and started-event rules."
"I'll fix it so the database decides, with an update that only matches a booking that is still confirmed. Then two cancels at the same moment can't both return the seats. That's the same atomic idea as the seat reservation."

Run pytest, confirm 1 failed, 78 passed with 200 == 409, and say "next" for Step 65 GREEN.

next

Step 65: GREEN, only a confirmed booking can be cancelled

The fix is in the database call. The update now matches only a booking whose status is still confirmed. MongoDB checks the status and changes it as one step, so even two cancels at the same moment can't both match, and the seats can only come back once. If nothing matched, we look again to tell the two cases apart: the booking isn't the user's, or it is already cancelled.

1. Add this to the end of backend\app\errors.py:

python
class BookingAlreadyCancelledError(DomainError):
    """Raised when someone cancels a booking that is already cancelled."""

    message = "Booking is already cancelled"

2. Replace backend\app\error_handlers.py:

python
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.errors import (
    AdminRequiredError,
    BookingAlreadyCancelledError,
    BookingNotFoundError,
    DomainError,
    EmailAlreadyRegisteredError,
    EventAlreadyStartedError,
    EventCodeAlreadyExistsError,
    EventNotFoundError,
    InvalidCredentialsError,
    NotAuthenticatedError,
    NotEnoughSeatsError,
)

# Which HTTP status each business error should produce.
STATUS_BY_ERROR: dict[type[DomainError], int] = {
    EmailAlreadyRegisteredError: status.HTTP_409_CONFLICT,
    EventCodeAlreadyExistsError: status.HTTP_409_CONFLICT,
    NotEnoughSeatsError: status.HTTP_409_CONFLICT,
    EventAlreadyStartedError: status.HTTP_409_CONFLICT,
    BookingAlreadyCancelledError: status.HTTP_409_CONFLICT,
    EventNotFoundError: status.HTTP_404_NOT_FOUND,
    BookingNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidCredentialsError: status.HTTP_401_UNAUTHORIZED,
    NotAuthenticatedError: status.HTTP_401_UNAUTHORIZED,
    AdminRequiredError: status.HTTP_403_FORBIDDEN,
}


def register_error_handlers(application: FastAPI) -> None:
    """Turn business errors raised anywhere in the app into clean JSON responses."""

    @application.exception_handler(DomainError)
    async def handle_domain_error(request: Request, error: DomainError):
        code = STATUS_BY_ERROR.get(type(error), status.HTTP_400_BAD_REQUEST)
        return JSONResponse(status_code=code, content={"detail": error.message})

3. Replace backend\app\services\booking_service.py (the whole file, so no edit is missed):

python
from datetime import datetime, timezone

from bson import ObjectId
from pymongo import DESCENDING, ReturnDocument
from pymongo.database import Database

from app.database import to_object_id
from app.errors import (
    BookingAlreadyCancelledError,
    BookingNotFoundError,
    EventAlreadyStartedError,
    EventNotFoundError,
    NotEnoughSeatsError,
)
from app.schemas import BookingResponse, UserResponse


def book_tickets(
    db: Database, event_id: str, user: UserResponse, tickets: int
) -> BookingResponse:
    """Book tickets for a user, use up the seats and return the booking."""
    event = db.events.find_one({"_id": to_object_id(event_id, EventNotFoundError)})
    if event is None:
        raise EventNotFoundError()

    now = datetime.now(timezone.utc)

    if event["starts_at"] <= now:
        raise EventAlreadyStartedError()
    if tickets > event["seats_available"]:
        raise NotEnoughSeatsError()

    _reserve_seats(db, event["_id"], tickets)

    booking = {
        "user_id": ObjectId(user.id),
        "event_id": event["_id"],
        "tickets": tickets,
        # The price is saved at booking time, so later price changes don't affect it.
        "total_price": event["ticket_price"] * tickets,
        "status": "confirmed",
        "booked_at": now,
    }
    db.bookings.insert_one(booking)  # MongoDB adds the "_id" to this dict.
    return to_booking_response(booking)


def list_user_bookings(db: Database, user: UserResponse) -> list[BookingResponse]:
    """Return the bookings made by this user, most recent first."""
    cursor = db.bookings.find({"user_id": ObjectId(user.id)}).sort(
        "booked_at", DESCENDING
    )
    return [to_booking_response(booking) for booking in cursor]


def cancel_booking(
    db: Database, booking_id: str, user: UserResponse
) -> BookingResponse:
    """Cancel one of the user's bookings and give its tickets back to the event."""
    owned = {"_id": ObjectId(booking_id), "user_id": ObjectId(user.id)}

    # Only a booking that is still confirmed matches, and MongoDB changes its
    # status in one step, so the seats can only be returned once.
    cancelled = db.bookings.find_one_and_update(
        {**owned, "status": "confirmed"},
        {"$set": {"status": "cancelled"}},
        return_document=ReturnDocument.AFTER,
    )
    if cancelled is None:
        if db.bookings.find_one(owned) is None:
            raise BookingNotFoundError()
        raise BookingAlreadyCancelledError()

    db.events.update_one(
        {"_id": cancelled["event_id"]},
        {"$inc": {"seats_available": cancelled["tickets"]}},
    )
    return to_booking_response(cancelled)


def to_booking_response(booking: dict) -> BookingResponse:
    """Turn a stored booking document into the details we send out."""
    return BookingResponse(
        id=str(booking["_id"]),
        event_id=str(booking["event_id"]),
        user_id=str(booking["user_id"]),
        tickets=booking["tickets"],
        total_price=booking["total_price"],
        status=booking["status"],
        booked_at=booking["booked_at"],
    )


def _reserve_seats(db: Database, event_id: ObjectId, tickets: int) -> None:
    """Take the seats, or raise if they ran out. This is the real guard."""
    # The seats are only subtracted if enough are still there, and MongoDB
    # does the check and the subtraction as one step.
    reserved = db.events.update_one(
        {"_id": event_id, "seats_available": {"$gte": tickets}},
        {"$inc": {"seats_available": -tickets}},
    )
    if reserved.matched_count == 0:
        raise NotEnoughSeatsError()

Run:

powershell
pytest

You should see 79 passed. The earlier tests for cancelling your own booking and for someone else's booking still pass, which shows the new status filter didn't break them.

Commit and push:

powershell
git add .
git commit -m "fix: refuse to cancel a booking that is already cancelled" -m "GREEN: cancel_booking only matches a booking that is still confirmed and changes its status in one database step, so the tickets go back to the event only once. When nothing matches it raises BookingNotFoundError if the booking is not the user's, or BookingAlreadyCancelledError (409 'Booking is already cancelled') if it is. An event that has started and a malformed id are not handled yet. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The rule 'a booking cannot be cancelled twice' is enforced by the database call itself. The update only matches status: confirmed, so two cancels at the same moment can't both win, and the seats are returned exactly once. It's the same atomic idea as the seat reservation."
"When the update matches nothing, there are two possible reasons, and I tell them apart with a second look. If the booking isn't the user's, it is a 404, which keeps the privacy rule. If it is theirs and already cancelled, it is a 409."
"The second lookup happens only on the failure path, so the normal cancel is still a single update."
"I didn't write a separate race test for this one. The filter on confirmed is what makes it atomic, and the double-cancel test proves the seats come back once. If you want, I can add a test that simulates two cancels at the same moment."

Run pytest, and when you see 79 passed, say "next". The Refactor step is a quick look. After that comes the assignment's remaining cancellation rule: a booking can only be cancelled before the event starts. The Red test will cancel a booking for an event that started yesterday and expect a clear error, with the booking still confirmed and the seats unchanged.

next

Step 65: REFACTOR, nothing needed

I looked at the code from this cycle. cancel_booking is a conditional update, one failure branch with two clear outcomes, and the seat return. The owned filter is named, and the comments say why each step exists. Splitting it now would hide the rules the assignment lists. The event-started rule is next, and cancel_booking is about to grow again, so I'll look at it once more after that rule is green, when the full shape is known. There is no refactor commit this time. Make sure your Green commit is pushed.

Step 66: RED, a booking for an event that has started can't be cancelled

The last cancellation rule from the assignment: a booking can only be cancelled before the event starts. Cancelling after the start would hand back seats for an event that is already happening, so the rule matters.

I'll answer 409 Conflict and reuse the message Event has already started. The same rule already exists for booking, so the client sees one consistent message, and the existing error class and 409 mapping already cover it.

The booking in the test is confirmed and belongs to the user, and it is for an event that started yesterday. The only reason to refuse is the date. The test also checks that the booking is still confirmed and that the seats didn't change.

Add this to the end of backend\tests\test_bookings_cancel.py:

python
def test_cancelling_a_booking_for_a_started_event_is_rejected(
    client, db, user_headers
):
    me = client.get("/api/auth/me", headers=user_headers).json()
    event_id = db.events.insert_one(
        make_event("EVT001", timedelta(days=-1), seats_available=8)
    ).inserted_id
    booking_id = db.bookings.insert_one(
        make_booking(me["id"], event_id, tickets=2)
    ).inserted_id

    response = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)

    assert response.status_code == 409
    assert response.json()["detail"] == "Event has already started"
    assert db.bookings.find_one({"_id": booking_id})["status"] == "confirmed"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 8

Run:

powershell
pytest

You should see 1 failed, 79 passed, with:

assert 200 == 409

That is the correct red. The cancel goes through for an event that already started.

Commit and push:

powershell
git add .
git commit -m "test: add failing test for cancelling a booking after the event started" -m "RED: cancelling a confirmed booking for an event that has already started should return 409 'Event has already started', leave the booking confirmed and leave the event's seats unchanged. The booking belongs to the user and is confirmed, so only the date can cause the refusal. It fails because the cancel goes through. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"This is the assignment's rule 'only before the event starts'. After the start, the seats can't be resold, so giving them back would only make the numbers wrong."
"The booking is the user's own and still confirmed, so the date is the only possible reason for the refusal. A test should fail only for the reason in its name."
"I reuse the booking rule's error and message. The frontend shows one clear message for 'the event has started', whether you try to book or cancel."
"I check the booking stays confirmed and the seats stay at 8. A refused cancel must change nothing."
"The tricky part for the Green step is the order. The date check has to happen before the booking is marked cancelled, or a refused cancel would still change the status. I'll keep that atomic idea: the status change must only happen when the rule allows it."

Run pytest, confirm 1 failed, 79 passed with 200 == 409, and say "next" for Step 66 GREEN.

next , and i ensure that this assissment submit today before at 10pm so please complete this assesment asap

Step 66: GREEN, refuse to cancel after the event started

Replace only the cancel_booking function in backend\app\services\booking_service.py:

python
def cancel_booking(
    db: Database, booking_id: str, user: UserResponse
) -> BookingResponse:
    """Cancel one of the user's bookings and give its tickets back to the event."""
    owned = {"_id": ObjectId(booking_id), "user_id": ObjectId(user.id)}

    booking = db.bookings.find_one(owned)
    if booking is None:
        raise BookingNotFoundError()
    if booking["status"] == "cancelled":
        raise BookingAlreadyCancelledError()

    # Checked before anything is changed, so a refused cancel changes nothing.
    event = db.events.find_one({"_id": booking["event_id"]})
    if event is None:
        raise EventNotFoundError()
    if event["starts_at"] <= datetime.now(timezone.utc):
        raise EventAlreadyStartedError()

    # Only a booking that is still confirmed matches, and MongoDB changes its
    # status in one step, so the seats can only be returned once.
    cancelled = db.bookings.find_one_and_update(
        {**owned, "status": "confirmed"},
        {"$set": {"status": "cancelled"}},
        return_document=ReturnDocument.AFTER,
    )
    if cancelled is None:
        # Someone cancelled it between our look and our update.
        raise BookingAlreadyCancelledError()

    db.events.update_one(
        {"_id": booking["event_id"]},
        {"$inc": {"seats_available": cancelled["tickets"]}},
    )
    return to_booking_response(cancelled)

Run pytest. You should see 80 passed.

powershell
git add .
git commit -m "feat: refuse to cancel a booking after the event has started" -m "GREEN: cancel_booking looks at the event's start time before changing anything and raises EventAlreadyStartedError (409), so a refused cancel leaves the booking confirmed and the seats unchanged. The atomic update on a confirmed booking is kept, so the seats still come back only once. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push
Plan to finish today

The strict one-step-at-a-time pace won't fit before 10pm, so from here I'll switch to batch mode. Each message gives one feature with all its tests and code. Your history will still show test commits before code commits, which is what the assignment asks for. I'll skip refactor commits that would change nothing.

Backend (about 1 hour, 3 more batches):

Cancelling with a missing or malformed booking id gives 404, and every booking route needs a login.
POST /api/events/:id/add-seats (admin only; seats must be at least 1; 404 for a missing event).
Deleting an event that has bookings is refused with a 409, which was my default. I'll also add CORS so the frontend can call the API, and a small script that makes a user an admin.

Frontend (the biggest part, about 2 to 3 hours): I'll give you a complete Vite + React + Tailwind app in 3 batches: login and register, the events dashboard with search and the Book dialog, then My Bookings and the admin screens.

Finish (about 45 minutes):

README with setup, screenshots and the "My AI Usage" section.
The pytest report with coverage (pytest --cov=app).
Optional deployment, only if time is left.

Two things that can get you rejected, so don't leave them for the last minute:

The prompts/ folder must hold this whole conversation, copied exactly as it is, in a file with the tool named (for example prompts/claude-chat.md). Summarised or edited history may lead to immediate rejection. You may remove passwords and local file paths. Start copying it now, since this chat is long, and paste the rest at the end.
Don't squash or rewrite your commits. They are the evidence of your TDD process.

Say "next" for backend batch 1. If your deadline gets tight, tell me and I'll skip optional parts first (deployment, then extra edge-case tests), and never the required ones.

next

Backend batch 1: booking id edge cases and login rules

Before starting, pytest should show 80 passed from the Step 66 Green.

1. Red: add the tests

Add this to the end of backend\tests\test_bookings_cancel.py, and add from bson import ObjectId at the top:

python
def test_cancelling_a_missing_booking_returns_404(client, user_headers):
    response = client.post(f"/api/bookings/{ObjectId()}/cancel", headers=user_headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Booking not found"


def test_cancelling_with_a_malformed_booking_id_returns_404(client, user_headers):
    response = client.post("/api/bookings/abc/cancel", headers=user_headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Booking not found"

Create backend\tests\test_bookings_auth.py:

python
import pytest

SOME_ID = "64b7f0c2a1b2c3d4e5f60718"


@pytest.mark.parametrize(
    "path",
    [f"/api/events/{SOME_ID}/book", f"/api/bookings/{SOME_ID}/cancel"],
)
def test_booking_routes_require_a_login(client, path):
    response = client.post(path, json={"tickets": 1})

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"

Run pytest. You should see 1 failed, 83 passed. Three of the four new cases pass right away, because the code already behaves that way, so they are characterization tests. The malformed id test fails with bson.errors.InvalidId. That is the red.

powershell
git add .
git commit -m "test: add tests for booking id edge cases and booking login rules" -m "RED: cancelling with a malformed booking id should return 404 'Booking not found'; it fails because ObjectId raises an error nothing catches. The missing booking case and the 401 checks for booking and cancelling already pass and pin those rules down. Used an AI assistant to write the tests." -m "Co-authored-by: Claude <noreply@anthropic.com>"
2. Green: one line

In backend\app\services\booking_service.py, inside cancel_booking, replace the owned = ... line with:

python
    owned = {
        "_id": to_object_id(booking_id, BookingNotFoundError),
        "user_id": ObjectId(user.id),
    }

Run pytest. You should see 84 passed.

powershell
git add .
git commit -m "fix: return 404 when cancelling with a malformed booking id" -m "GREEN: cancel_booking converts the booking id with the shared to_object_id helper, so an id like 'abc' raises BookingNotFoundError and gets the same clean 404 as a booking that does not exist. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

Interview line: "A malformed id and a missing id give the same 404, so a client can't learn how my ids are built. I reused the shared helper, so every route with an id follows one rule."

Say "next" for backend batch 2: the add-seats endpoint.

nott show the owned=... in cancel_booking function

def cancel_booking(
    db: Database, booking_id: str, user: UserResponse
) -> BookingResponse:
    """Cancel one of the user's bookings and give its tickets back to the event."""
    owned = {"_id": ObjectId(booking_id), "user_id": ObjectId(user.id)}

    booking = db.bookings.find_one(owned)
    if booking is None:
        raise BookingNotFoundError()
    if booking["status"] == "cancelled":
        raise BookingAlreadyCancelledError()

    # Checked before anything is changed, so a refused cancel changes nothing.
    event = db.events.find_one({"_id": booking["event_id"]})
    if event is None:
        raise EventNotFoundError()
    if event["starts_at"] <= datetime.now(timezone.utc):
        raise EventAlreadyStartedError()

    # Only a booking that is still confirmed matches, and MongoDB changes its
    # status in one step, so the seats can only be returned once.
    cancelled = db.bookings.find_one_and_update(
        {**owned, "status": "confirmed"},
        {"$set": {"status": "cancelled"}},
        return_document=ReturnDocument.AFTER,
    )
    if cancelled is None:
        # Someone cancelled it between our look and our update.
        raise BookingAlreadyCancelledError()

    db.events.update_one(
        {"_id": booking["event_id"]},
        {"$inc": {"seats_available": cancelled["tickets"]}},
    )
    return to_booking_response(cancelled)
Checking how the booking cancellation code reads the ownership filter.

Your function is correct. The line to change is the first one inside it, the owned = ... line. Here is the whole function with the change applied, so you can paste it over the old one:

python
def cancel_booking(
    db: Database, booking_id: str, user: UserResponse
) -> BookingResponse:
    """Cancel one of the user's bookings and give its tickets back to the event."""
    owned = {
        "_id": to_object_id(booking_id, BookingNotFoundError),
        "user_id": ObjectId(user.id),
    }

    booking = db.bookings.find_one(owned)
    if booking is None:
        raise BookingNotFoundError()
    if booking["status"] == "cancelled":
        raise BookingAlreadyCancelledError()

    # Checked before anything is changed, so a refused cancel changes nothing.
    event = db.events.find_one({"_id": booking["event_id"]})
    if event is None:
        raise EventNotFoundError()
    if event["starts_at"] <= datetime.now(timezone.utc):
        raise EventAlreadyStartedError()

    # Only a booking that is still confirmed matches, and MongoDB changes its
    # status in one step, so the seats can only be returned once.
    cancelled = db.bookings.find_one_and_update(
        {**owned, "status": "confirmed"},
        {"$set": {"status": "cancelled"}},
        return_document=ReturnDocument.AFTER,
    )
    if cancelled is None:
        # Someone cancelled it between our look and our update.
        raise BookingAlreadyCancelledError()

    db.events.update_one(
        {"_id": booking["event_id"]},
        {"$inc": {"seats_available": cancelled["tickets"]}},
    )
    return to_booking_response(cancelled)

The only difference from yours is that ObjectId(booking_id) became to_object_id(booking_id, BookingNotFoundError). to_object_id is already imported at the top of the file, from the booking refactor, so you don't need a new import.

Run pytest. You should see 84 passed. If you see a different number, paste the output and I'll check it.

Then commit and push:

powershell
git add .
git commit -m "fix: return 404 when cancelling with a malformed booking id" -m "GREEN: cancel_booking converts the booking id with the shared to_object_id helper, so an id like 'abc' raises BookingNotFoundError and gets the same clean 404 as a booking that does not exist. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

Say "next" for backend batch 2: the add-seats endpoint.

next

Backend batch 2: add-seats

Before starting, pytest should show 84 passed.

1. Red: add the tests

Create backend\tests\test_events_add_seats.py:

python
from datetime import timedelta

import pytest
from bson import ObjectId

from tests.helpers import make_event


def make_event_with_seats(db, seats: int):
    return db.events.insert_one(
        make_event("EVT001", timedelta(days=10), seats_available=seats)
    ).inserted_id


def test_normal_user_cannot_add_seats(client, db, user_headers):
    event_id = make_event_with_seats(db, 10)

    response = client.post(
        f"/api/events/{event_id}/add-seats", json={"seats": 5}, headers=user_headers
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"
    assert db.events.find_one({"_id": event_id})["seats_available"] == 10


def test_admin_can_add_seats(client, db, admin_headers):
    event_id = make_event_with_seats(db, 10)

    response = client.post(
        f"/api/events/{event_id}/add-seats", json={"seats": 50}, headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == str(event_id)
    assert response.json()["seats_available"] == 60
    assert db.events.find_one({"_id": event_id})["seats_available"] == 60


@pytest.mark.parametrize("bad_seats", [0, -5, 1.5])
def test_adding_an_invalid_number_of_seats_is_rejected(
    client, db, admin_headers, bad_seats
):
    event_id = make_event_with_seats(db, 10)

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": bad_seats},
        headers=admin_headers,
    )

    assert response.status_code == 422
    assert db.events.find_one({"_id": event_id})["seats_available"] == 10


def test_adding_seats_to_a_missing_event_returns_404(client, admin_headers):
    response = client.post(
        f"/api/events/{ObjectId()}/add-seats", json={"seats": 5}, headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_adding_seats_with_a_malformed_id_returns_404(client, admin_headers):
    response = client.post(
        "/api/events/abc/add-seats", json={"seats": 5}, headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_adding_seats_requires_a_login(client):
    response = client.post(
        "/api/events/64b7f0c2a1b2c3d4e5f60718/add-seats", json={"seats": 5}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"

Run pytest. You should see 8 failed, 84 passed. The route doesn't exist, so every case fails with a 404. That is the correct red.

powershell
git add .
git commit -m "test: add failing tests for the add-seats endpoint" -m "RED: POST /api/events/{id}/add-seats should be admin only, add the given number of seats to the event and return it, reject 0, negative and fractional seat numbers with 422 and leave the seats unchanged, return 404 for a missing or malformed event id, and require a login. They all fail because the route does not exist yet. Used an AI assistant to write the tests." -m "Co-authored-by: Claude <noreply@anthropic.com>"
2. Green: the schema, service and route

Schema. Add this to the end of backend\app\schemas.py:

python
class SeatsAdd(BaseModel):
    """Data an admin sends to add seats to an event."""

    seats: int = Field(ge=1)

Service. Add this to backend\app\services\event_service.py, right after delete_event:

python
def add_seats(db: Database, event_id: str, seats: int) -> EventResponse:
    """Add seats to an event and return the updated event."""
    # $inc adds inside the database, so two admins adding at once both count.
    updated = db.events.find_one_and_update(
        {"_id": to_object_id(event_id, EventNotFoundError)},
        {"$inc": {"seats_available": seats}},
        return_document=ReturnDocument.AFTER,
    )
    if updated is None:
        raise EventNotFoundError()
    return to_event_response(updated)

Route. Replace backend\app\routers\events.py (the whole file, so no import is missed):

python
from datetime import date

from fastapi import APIRouter, Depends, status
from pymongo.database import Database

from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.schemas import (
    BookingCreate,
    BookingResponse,
    EventCreate,
    EventResponse,
    SeatsAdd,
    UserResponse,
)
from app.services import booking_service, event_service

router = APIRouter(prefix="/api", tags=["events"])


@router.post(
    "/events",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_event(event: EventCreate, db: Database = Depends(get_db)):
    """Create an event. Admin only."""
    return event_service.create_event(db, event)


@router.get(
    "/events",
    response_model=list[EventResponse],
    dependencies=[Depends(get_current_user)],
)
def list_events(db: Database = Depends(get_db)):
    """List events. Any logged-in user may call this."""
    return event_service.list_events(db)


@router.put(
    "/events/{event_id}",
    response_model=EventResponse,
    dependencies=[Depends(require_admin)],
)
def update_event(
    event_id: str, event: EventCreate, db: Database = Depends(get_db)
):
    """Update an event. Admin only."""
    return event_service.update_event(db, event_id, event)


@router.delete(
    "/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_event(event_id: str, db: Database = Depends(get_db)):
    """Delete an event. Admin only."""
    event_service.delete_event(db, event_id)


@router.get(
    "/events/search",
    response_model=list[EventResponse],
    dependencies=[Depends(get_current_user)],
)
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: Database = Depends(get_db),
):
    """Search events. Any logged-in user may call this."""
    return event_service.search_events(
        db,
        name=name,
        venue=venue,
        category=category,
        min_price=min_price,
        max_price=max_price,
        date_from=date_from,
        date_to=date_to,
    )


@router.post(
    "/events/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def book_event(
    event_id: str,
    booking: BookingCreate,
    current_user: UserResponse = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    """Book tickets for an event. Any logged-in user may call this."""
    return booking_service.book_tickets(db, event_id, current_user, booking.tickets)


@router.post(
    "/events/{event_id}/add-seats",
    response_model=EventResponse,
    dependencies=[Depends(require_admin)],
)
def add_seats(event_id: str, body: SeatsAdd, db: Database = Depends(get_db)):
    """Add seats to an event. Admin only."""
    return event_service.add_seats(db, event_id, body.seats)

Run pytest. You should see 92 passed.

powershell
git add .
git commit -m "feat: add admin-only endpoint to add seats to an event" -m "GREEN: POST /api/events/{id}/add-seats adds the given number of seats with an atomic increment and returns the updated event. The seat number must be a whole number of at least 1, a missing or malformed event id gives 404, and only admins may call it. Used an AI assistant to write the schema, service and route." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

Interview line: "Adding seats is one atomic $inc in the database, so two admins adding at the same moment both count. The seat number is validated by the schema, so the service only ever sees a sane number. Admin-only and missing-event handling reuse the same guard and error as every other event route."

Say "next" for backend batch 3: refuse to delete an event that has bookings, CORS for the frontend, and the script that makes a user an admin.

next

Backend batch 3: four small features

Before starting, pytest should show 92 passed. The frontend needs three more things from the backend, so this batch has four short cycles (each is a test commit, then a code commit):

A. Refuse to delete an event that has bookings, which was my default.
B. Return the event name and start time with each booking. "My Bookings" needs them to show something readable and to hide the Cancel button when the event has started.
C. CORS, so the React app can call the API.
D. A script to make a user an admin.

Decision for A: any booking, confirmed or cancelled, blocks the delete. That keeps every booking pointing at a real event. Tell me if you want only confirmed bookings to block.

A. Red: an event with bookings can't be deleted

In backend\tests\test_events_delete.py, change the helpers import to:

python
from tests.helpers import make_booking, make_event

Add this at the end of the file:

python
def test_deleting_an_event_with_bookings_is_rejected(client, db, admin_headers):
    event_id = db.events.insert_one(make_event("EVT001", timedelta(days=10))).inserted_id
    db.bookings.insert_one(make_booking(str(ObjectId()), event_id))

    response = client.delete(f"/api/events/{event_id}", headers=admin_headers)

    assert response.status_code == 409
    assert response.json()["detail"] == "Event has bookings and cannot be deleted"
    assert db.events.count_documents({"_id": event_id}) == 1

Run pytest. You should see 1 failed, 92 passed, with assert 204 == 409.

powershell
git add .
git commit -m "test: add failing test that an event with bookings cannot be deleted" -m "RED: deleting an event that has a booking should return 409 'Event has bookings and cannot be deleted' and keep the event. It fails because the event is deleted and its booking is left pointing at nothing. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
A. Green

Add this to the end of backend\app\errors.py:

python
class EventHasBookingsError(DomainError):
    """Raised when an admin deletes an event that people have booked."""

    message = "Event has bookings and cannot be deleted"

Replace backend\app\error_handlers.py:

python
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.errors import (
    AdminRequiredError,
    BookingAlreadyCancelledError,
    BookingNotFoundError,
    DomainError,
    EmailAlreadyRegisteredError,
    EventAlreadyStartedError,
    EventCodeAlreadyExistsError,
    EventHasBookingsError,
    EventNotFoundError,
    InvalidCredentialsError,
    NotAuthenticatedError,
    NotEnoughSeatsError,
)

# Which HTTP status each business error should produce.
STATUS_BY_ERROR: dict[type[DomainError], int] = {
    EmailAlreadyRegisteredError: status.HTTP_409_CONFLICT,
    EventCodeAlreadyExistsError: status.HTTP_409_CONFLICT,
    NotEnoughSeatsError: status.HTTP_409_CONFLICT,
    EventAlreadyStartedError: status.HTTP_409_CONFLICT,
    BookingAlreadyCancelledError: status.HTTP_409_CONFLICT,
    EventHasBookingsError: status.HTTP_409_CONFLICT,
    EventNotFoundError: status.HTTP_404_NOT_FOUND,
    BookingNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidCredentialsError: status.HTTP_401_UNAUTHORIZED,
    NotAuthenticatedError: status.HTTP_401_UNAUTHORIZED,
    AdminRequiredError: status.HTTP_403_FORBIDDEN,
}


def register_error_handlers(application: FastAPI) -> None:
    """Turn business errors raised anywhere in the app into clean JSON responses."""

    @application.exception_handler(DomainError)
    async def handle_domain_error(request: Request, error: DomainError):
        code = STATUS_BY_ERROR.get(type(error), status.HTTP_400_BAD_REQUEST)
        return JSONResponse(status_code=code, content={"detail": error.message})

In backend\app\services\event_service.py, add EventHasBookingsError to the errors import:

python
from app.errors import (
    EventCodeAlreadyExistsError,
    EventHasBookingsError,
    EventNotFoundError,
)

Then replace only delete_event:

python
def delete_event(db: Database, event_id: str) -> None:
    """Delete the event with this id, unless people have booked it."""
    object_id = to_object_id(event_id, EventNotFoundError)

    if db.bookings.find_one({"event_id": object_id}):
        raise EventHasBookingsError()

    result = db.events.delete_one({"_id": object_id})
    if result.deleted_count == 0:
        raise EventNotFoundError()

Run pytest. You should see 93 passed.

powershell
git add .
git commit -m "feat: refuse to delete an event that has bookings" -m "GREEN: delete_event raises EventHasBookingsError (409) when any booking, confirmed or cancelled, points at the event, so no booking is left without its event. A booking made in the instant between the check and the delete could still slip through; this is a known limitation. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"

Interview line: "Deleting an event that people booked would leave bookings pointing at nothing, so the API refuses with a 409. The admin has to deal with the bookings first. I accept one small gap, a booking in the instant between the check and the delete, and I wrote it in the commit message."

B. Red: bookings include the event name and start time

In backend\tests\test_bookings_list.py, add this at the end:

python
def test_bookings_include_the_event_name_and_start_time(client, db, user_headers):
    me = client.get("/api/auth/me", headers=user_headers).json()
    event = make_event("EVT001", timedelta(days=10), name="Jazz Night")
    event_id = db.events.insert_one(event).inserted_id
    db.bookings.insert_one(make_booking(me["id"], event_id))

    response = client.get("/api/bookings/me", headers=user_headers)

    booking = response.json()[0]
    assert booking["event_name"] == "Jazz Night"
    shown = datetime.fromisoformat(booking["event_starts_at"])
    assert abs(shown - event["starts_at"]) < timedelta(seconds=1)

Run pytest. You should see 1 failed, 93 passed, with KeyError: 'event_name'.

powershell
git add .
git commit -m "test: add failing test that listed bookings include the event name and start time" -m "RED: GET /api/bookings/me should show each booking's event name and start time, so My Bookings can display them and hide Cancel once the event has started. It fails because the booking response only carries the event id. Used an AI assistant to write the test." -m "Co-authored-by: Claude <noreply@anthropic.com>"
B. Green

In backend\app\schemas.py, replace only BookingResponse:

python
class BookingResponse(BaseModel):
    """A booking as we send it back."""

    id: str
    event_id: str
    user_id: str
    tickets: int
    total_price: float
    status: str
    booked_at: datetime
    event_name: str | None = None
    event_starts_at: datetime | None = None

In backend\app\services\booking_service.py, replace list_user_bookings and to_booking_response:

python
def list_user_bookings(db: Database, user: UserResponse) -> list[BookingResponse]:
    """Return the bookings made by this user, most recent first."""
    bookings = list(
        db.bookings.find({"user_id": ObjectId(user.id)}).sort("booked_at", DESCENDING)
    )
    # One query for all the events, instead of one query per booking.
    event_ids = list({booking["event_id"] for booking in bookings})
    events = {event["_id"]: event for event in db.events.find({"_id": {"$in": event_ids}})}
    return [
        to_booking_response(booking, events.get(booking["event_id"]))
        for booking in bookings
    ]


def to_booking_response(booking: dict, event: dict | None = None) -> BookingResponse:
    """Turn a stored booking document into the details we send out."""
    return BookingResponse(
        id=str(booking["_id"]),
        event_id=str(booking["event_id"]),
        user_id=str(booking["user_id"]),
        tickets=booking["tickets"],
        total_price=booking["total_price"],
        status=booking["status"],
        booked_at=booking["booked_at"],
        event_name=event["name"] if event else None,
        event_starts_at=event["starts_at"] if event else None,
    )

Run pytest. You should see 94 passed.

powershell
git add .
git commit -m "feat: show the event name and start time on listed bookings" -m "GREEN: list_user_bookings loads all the needed events in one query and adds each event's name and start time to its booking, so the frontend can show them and hide Cancel for events that have started. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"

Interview line: "My Bookings needs the event name and date. I fetch all the events for the user's bookings in a single query and match them in memory, so a user with 50 bookings costs two database queries, not 51."

C. Red: the frontend may call the API (CORS)

Browsers block a page on one address from calling an API on another unless the API says it's allowed. The React dev server runs on localhost:5173 and the API on localhost:8000.

Create backend\tests\test_cors.py:

python
def test_the_frontend_origin_is_allowed_to_call_the_api(client):
    origin = "http://localhost:5173"

    response = client.options(
        "/api/events",
        headers={"Origin": origin, "Access-Control-Request-Method": "GET"},
    )

    assert response.headers.get("access-control-allow-origin") == origin


def test_an_unknown_origin_is_not_allowed(client):
    response = client.options(
        "/api/events",
        headers={
            "Origin": "http://evil.example.com",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.headers.get("access-control-allow-origin") is None

Run pytest. You should see 1 failed, 94 passed. The first test fails with assert None == 'http://localhost:5173'. The second passes right away, as a characterization test that pins down the safe default.

powershell
git add .
git commit -m "test: add failing test that the frontend origin may call the API" -m "RED: a preflight request from http://localhost:5173 should be answered with that origin allowed, and an unknown origin should not be allowed. The first fails because no CORS rules exist yet; the second already passes and pins the safe default. Used an AI assistant to write the tests." -m "Co-authored-by: Claude <noreply@anthropic.com>"
C. Green

Replace backend\app\config.py:

python
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings, loaded from environment variables or the .env file."""

    mongodb_url: str
    database_name: str = "event_booking"
    test_database_name: str = "event_booking_test"

    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # Addresses allowed to call the API from a browser, separated by commas.
    cors_origins: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()

Replace backend\app\main.py:

python
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import ensure_indexes, get_db
from app.error_handlers import register_error_handlers
from app.routers import auth, bookings, events, health


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Run setup once when the server starts."""
    ensure_indexes(get_db())
    yield


def create_app() -> FastAPI:
    """Build the FastAPI application and register all routers."""
    application = FastAPI(title="Event Ticket Booking API", lifespan=lifespan)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=[origin.strip() for origin in settings.cors_origins.split(",")],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_error_handlers(application)
    application.include_router(health.router)
    application.include_router(auth.router)
    application.include_router(events.router)
    application.include_router(bookings.router)
    return application


app = create_app()

Add this line to backend\.env.example (you don't need it in .env, because there's a default):

CORS_ORIGINS=http://localhost:5173

Run pytest. You should see 95 passed.

powershell
git add .
git commit -m "feat: allow the frontend origin to call the API" -m "GREEN: added CORS middleware that only allows the origins listed in the CORS_ORIGINS setting, which defaults to the Vite dev server at http://localhost:5173. Unknown origins stay blocked. Used an AI assistant to write the change." -m "Co-authored-by: Claude <noreply@anthropic.com>"

Interview line: "Browsers block cross-origin API calls unless the server allows the origin. I allow only the origins in a setting, not everything, so a random website can't call my API from a user's browser. For deployment I just set CORS_ORIGINS to the real frontend address."

D. Red: a way to make a user an admin

Nobody can become an admin through the API, by design, so an operator needs a tool. The logic goes in a tested function, and a thin script calls it.

Create backend\tests\test_make_admin.py:

python
from app.services.user_service import promote_to_admin


def test_promote_makes_an_existing_user_an_admin(
    client, db, registered_user, credentials
):
    assert promote_to_admin(db, credentials["email"]) is True
    assert db.users.find_one({"email": credentials["email"]})["role"] == "admin"


def test_promote_an_unknown_email_returns_false(db):
    assert promote_to_admin(db, "nobody@example.com") is False

Run pytest. This time the whole run stops with a collection error, not a normal failure, because the function being imported doesn't exist:

ImportError: cannot import name 'promote_to_admin' from 'app.services.user_service'

That is the correct red.

powershell
git add .
git commit -m "test: add failing tests for promoting a user to admin" -m "RED: promote_to_admin should change an existing user's role to admin and return True, and return False for an email nobody registered. They fail because the function does not exist yet. Used an AI assistant to write the tests." -m "Co-authored-by: Claude <noreply@anthropic.com>"
D. Green

Add this function to backend\app\services\user_service.py, right after login_user:

python
def promote_to_admin(db: Database, email: str) -> bool:
    """Make the user with this email an admin. Returns False if there is no such user."""
    result = db.users.update_one({"email": email}, {"$set": {"role": "admin"}})
    return result.matched_count == 1

Create the script:

powershell
mkdir scripts
New-Item scripts\__init__.py -ItemType File

Create backend\scripts\make_admin.py:

python
"""Make a registered user an admin.

Usage (from the backend folder):
    python -m scripts.make_admin someone@example.com
"""

import sys

from app.database import get_db
from app.services.user_service import promote_to_admin


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python -m scripts.make_admin <email>")
        return 1

    email = sys.argv[1]
    if promote_to_admin(get_db(), email):
        print(f"{email} is now an admin.")
        return 0

    print(f"No user is registered with the email {email}.")
    return 1


if __name__ == "__main__":
    sys.exit(main())

Run pytest. You should see 97 passed.

powershell
git add .
git commit -m "feat: add a script to make a registered user an admin" -m "GREEN: promote_to_admin sets a user's role to admin and reports whether the user existed, and scripts/make_admin.py calls it from the command line against the real database. Admins cannot be created through the API on purpose. Used an AI assistant to write the function and script." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

Interview line: "No API route can create an admin, on purpose, so nobody can promote themselves. Admins are made by someone with access to the server, through a small script. The logic is a tested function and the script is just a thin wrapper around it."

Backend is done

You should have 97 passed. Check the coverage number now, because the README needs it:

powershell
pytest --cov=app --cov-report=term-missing

(pytest-cov is already installed. Your earlier output showed cov-7.1.0.) Keep that output for the README.

Run the API by hand once, to make sure it works outside the tests:

powershell
uvicorn app.main:app --reload

Open http://localhost:8000/docs, then stop the server with Ctrl+C. Register a user there, and make yourself an admin with python -m scripts.make_admin your@email.com.

Say "next" for the frontend, batch 1: the Vite + React + Tailwind project, the login and register pages, and the token handling.

commit command for claude-chat.md file in rrepo

You run the commands from the repo root, not from backend.

powershell
cd C:\Users\[REDACTED]\Downloads\event-ticket-booking
mkdir prompts

Save the conversation as prompts\claude-chat.md. Paste it exactly as it is, with no summarising or editing, and put a one-line note at the top saying the tool is Claude (Anthropic). Then check that the file is in the right place and commit it:

powershell
dir prompts
git add prompts/claude-chat.md
git commit -m "docs: add AI chat history for the assessment" -m "Exact copy of the Claude conversation used to plan and build this project step by step with TDD, saved unedited as the assignment requires. Used an AI assistant throughout." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

Before you commit, check these:

Secrets: the assignment allows redacting credentials, personal information and local file paths, and nothing else. Search the file for any real password, the MongoDB connection string and your JWT secret. Replace only those with [REDACTED]. The C:\Users\[REDACTED]\... paths may be replaced too.
Location: the folder must be prompts/ at the repo root, not inside backend.
No squashing: don't rewrite your commit history later, because the Red-Green pattern in it is what they check.

This chat will keep growing as we build the frontend. Before you submit, replace the file with the full, final conversation and commit it again:

powershell
git add prompts/claude-chat.md
git commit -m "docs: update AI chat history with the full conversation" -m "Complete, unedited copy of the Claude conversation, including the frontend work." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

If you use any other AI tool, even once, it needs its own file in prompts/ too.

Say "next" when you're ready for frontend batch 1.

now frontend next

Frontend batch 1: project setup, login and register

Frontend tests are optional in the assignment, but a few good ones show care, so each step below is still test first. This batch is three commits:

The empty project (a chore).
The tests, which fail (red).
The code that makes them pass (green).

You need Node 20 or newer. Check with node -v.

Commit 1: the project skeleton
powershell
cd C:\Users\[REDACTED]\Downloads\event-ticket-booking
mkdir frontend
cd frontend
mkdir src, src\pages, src\components, src\test

Create frontend\package.json:

json
{
  "name": "event-ticket-booking-frontend",
  "private": true,
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview",
    "test": "vitest run"
  }
}

Install the libraries:

powershell
npm install react react-dom react-router-dom
npm install -D vite @vitejs/plugin-react tailwindcss @tailwindcss/vite vitest jsdom @testing-library/react @testing-library/user-event @testing-library/jest-dom

Create frontend\vite.config.js:

js
import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: { port: 5173 },
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: './src/test/setup.js',
  },
})

Create frontend\index.html:

html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Event Ticket Booking</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>

Create frontend\src\index.css:

css
@import "tailwindcss";

body {
  @apply bg-slate-50 text-slate-900 antialiased;
}

Create frontend\src\test\setup.js:

js
import '@testing-library/jest-dom/vitest'
import { afterEach } from 'vitest'

// Every test starts without a saved login.
afterEach(() => {
  localStorage.clear()
})

Create frontend\.env.example:

VITE_API_URL=http://localhost:8000

Create frontend\.gitignore:

node_modules
dist
.env

Commit:

powershell
cd ..
git add .
git commit -m "chore: set up the React, Vite and Tailwind frontend with Vitest" -m "Created the frontend folder with Vite, React, React Router, Tailwind and a Vitest test setup that uses jsdom and clears the saved login between tests. Used an AI assistant to suggest the setup." -m "Co-authored-by: Claude <noreply@anthropic.com>"
cd frontend
Commit 2 (RED): the tests

Create frontend\src\api.test.js:

js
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

Create frontend\src\pages\LoginPage.test.jsx:

jsx
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { tokenStore } from '../api.js'
import { AuthProvider } from '../auth.jsx'
import LoginPage from './LoginPage.jsx'

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })

const asha = { id: '1', name: 'Asha', email: 'asha@example.com', role: 'user' }

function renderLoginPage() {
  render(
    <MemoryRouter initialEntries={['/login']}>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/" element={<p>Home page</p>} />
        </Routes>
      </AuthProvider>
    </MemoryRouter>,
  )
}

async function fillInAndSubmit() {
  const user = userEvent.setup()
  await user.type(screen.getByLabelText(/email/i), 'asha@example.com')
  await user.type(screen.getByLabelText(/password/i), 'Secret123')
  await user.click(screen.getByRole('button', { name: /log in/i }))
}

describe('LoginPage', () => {
  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn())
  })
  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('logs in, saves the token and opens the home page', async () => {
    fetch.mockImplementation(async (url) =>
      url.endsWith('/api/auth/login')
        ? json({ access_token: 'abc', token_type: 'bearer' })
        : json(asha),
    )
    renderLoginPage()

    await fillInAndSubmit()

    expect(await screen.findByText('Home page')).toBeInTheDocument()
    expect(tokenStore.get()).toBe('abc')
  })

  it('shows the error and stays on the page when the login is wrong', async () => {
    fetch.mockImplementation(async () =>
      json({ detail: 'Invalid email or password' }, 401),
    )
    renderLoginPage()

    await fillInAndSubmit()

    expect(await screen.findByText('Invalid email or password')).toBeInTheDocument()
    expect(screen.queryByText('Home page')).not.toBeInTheDocument()
    expect(tokenStore.get()).toBeNull()
  })
})

Run:

powershell
npm test

You should see 2 failed test files, with errors like Failed to resolve import "./api.js". That is the correct red, because none of the code exists yet.

powershell
cd ..
git add .
git commit -m "test: add failing tests for the API client and the login page" -m "RED: the API client should send the JSON body and saved token, skip empty search values but keep zero, throw the server's message, turn validation errors into readable text, return null for 204, explain unreachable servers and announce an expired login. The login page should log in, save the token and open the home page, or show the error and stay put. They fail because none of the code exists yet. Used an AI assistant to write the tests." -m "Co-authored-by: Claude <noreply@anthropic.com>"
cd frontend
Commit 3 (GREEN): the code

Create frontend\src\api.js:

js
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
}

Create frontend\src\auth.jsx:

jsx
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { api, tokenStore } from './api.js'

const AuthContext = createContext(null)

/** Keeps track of who is logged in and offers login, register and logout. */
export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  // We only need to wait if a saved token has to be checked first.
  const [loading, setLoading] = useState(Boolean(tokenStore.get()))

  const logout = useCallback(() => {
    tokenStore.clear()
    setUser(null)
  }, [])

  // On page load, restore the session from the saved token.
  useEffect(() => {
    if (!tokenStore.get()) return
    api
      .me()
      .then(setUser)
      .catch(() => tokenStore.clear())
      .finally(() => setLoading(false))
  }, [])

  // The API client announces when the saved token is no longer accepted.
  useEffect(() => {
    window.addEventListener('auth:expired', logout)
    return () => window.removeEventListener('auth:expired', logout)
  }, [logout])

  const login = useCallback(async (email, password) => {
    const { access_token: token } = await api.login(email, password)
    tokenStore.set(token)
    try {
      setUser(await api.me())
    } catch (error) {
      tokenStore.clear()
      throw error
    }
  }, [])

  const register = useCallback(
    async (name, email, password) => {
      await api.register(name, email, password)
      await login(email, password)
    },
    [login],
  )

  const value = useMemo(
    () => ({ user, loading, login, register, logout }),
    [user, loading, login, register, logout],
  )
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) throw new Error('useAuth must be used inside AuthProvider')
  return context
}

Create frontend\src\components\AuthCard.jsx:

jsx
/** The centered card shared by the login and register pages. */
export default function AuthCard({ title, subtitle, children, footer }) {
  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-indigo-600 via-purple-600 to-pink-500 px-4 py-10">
      <div className="w-full max-w-md rounded-2xl bg-white p-8 shadow-2xl">
        <div className="mb-6 text-center">
          <div className="mb-2 text-4xl" aria-hidden="true">
            🎟️
          </div>
          <h1 className="text-2xl font-bold text-slate-900">{title}</h1>
          <p className="mt-1 text-sm text-slate-500">{subtitle}</p>
        </div>
        {children}
        <p className="mt-6 text-center text-sm text-slate-500">{footer}</p>
      </div>
    </div>
  )
}

Create frontend\src\components\Field.jsx:

jsx
/** A labelled text input. The label is linked to the input for screen readers. */
export default function Field({ label, id, ...inputProps }) {
  return (
    <div>
      <label htmlFor={id} className="mb-1 block text-sm font-medium text-slate-700">
        {label}
      </label>
      <input
        id={id}
        className="w-full rounded-lg border border-slate-300 px-3 py-2 text-slate-900 shadow-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200"
        {...inputProps}
      />
    </div>
  )
}

Create frontend\src\components\ProtectedRoute.jsx:

jsx
import { Navigate } from 'react-router-dom'
import { useAuth } from '../auth.jsx'

/** Shows the page only to logged-in users and sends everyone else to the login page. */
export default function ProtectedRoute({ children }) {
  const { user, loading } = useAuth()

  if (loading) return <p className="p-8 text-center text-slate-500">Loading…</p>
  if (!user) return <Navigate to="/login" replace />
  return children
}

Create frontend\src\pages\LoginPage.jsx:

jsx
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth.jsx'
import AuthCard from '../components/AuthCard.jsx'
import Field from '../components/Field.jsx'

export default function LoginPage() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      await login(email, password)
      navigate('/')
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <AuthCard
      title="Welcome back"
      subtitle="Log in to book your next event"
      footer={
        <>
          New here?{' '}
          <Link to="/register" className="font-semibold text-indigo-600 hover:underline">
            Create an account
          </Link>
        </>
      }
    >
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && (
          <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
            {error}
          </p>
        )}
        <Field
          label="Email"
          id="email"
          type="email"
          required
          value={email}
          onChange={(event) => setEmail(event.target.value)}
        />
        <Field
          label="Password"
          id="password"
          type="password"
          required
          value={password}
          onChange={(event) => setPassword(event.target.value)}
        />
        <button
          type="submit"
          disabled={busy}
          className="w-full rounded-lg bg-indigo-600 py-2.5 font-semibold text-white transition hover:bg-indigo-700 disabled:opacity-60"
        >
          {busy ? 'Logging in…' : 'Log in'}
        </button>
      </form>
    </AuthCard>
  )
}

Create frontend\src\pages\RegisterPage.jsx:

jsx
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth.jsx'
import AuthCard from '../components/AuthCard.jsx'
import Field from '../components/Field.jsx'

export default function RegisterPage() {
  const { register } = useAuth()
  const navigate = useNavigate()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      await register(name, email, password)
      navigate('/')
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <AuthCard
      title="Create your account"
      subtitle="It takes less than a minute"
      footer={
        <>
          Already have an account?{' '}
          <Link to="/login" className="font-semibold text-indigo-600 hover:underline">
            Log in
          </Link>
        </>
      }
    >
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && (
          <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
            {error}
          </p>
        )}
        <Field
          label="Name"
          id="name"
          required
          value={name}
          onChange={(event) => setName(event.target.value)}
        />
        <Field
          label="Email"
          id="email"
          type="email"
          required
          value={email}
          onChange={(event) => setEmail(event.target.value)}
        />
        <Field
          label="Password (at least 8 characters)"
          id="password"
          type="password"
          required
          minLength={8}
          value={password}
          onChange={(event) => setPassword(event.target.value)}
        />
        <button
          type="submit"
          disabled={busy}
          className="w-full rounded-lg bg-indigo-600 py-2.5 font-semibold text-white transition hover:bg-indigo-700 disabled:opacity-60"
        >
          {busy ? 'Creating account…' : 'Sign up'}
        </button>
      </form>
    </AuthCard>
  )
}

Create frontend\src\pages\HomePage.jsx (a placeholder, replaced in the next batch):

jsx
import { useAuth } from '../auth.jsx'

export default function HomePage() {
  const { user, logout } = useAuth()

  return (
    <main className="mx-auto max-w-3xl p-8">
      <h1 className="text-2xl font-bold">Home page</h1>
      <p className="mt-2 text-slate-600">
        Signed in as {user.name} ({user.role}).
      </p>
      <button
        onClick={logout}
        className="mt-4 rounded-lg bg-slate-900 px-4 py-2 text-white hover:bg-slate-700"
      >
        Log out
      </button>
    </main>
  )
}

Create frontend\src\App.jsx:

jsx
import { Route, Routes } from 'react-router-dom'
import ProtectedRoute from './components/ProtectedRoute.jsx'
import HomePage from './pages/HomePage.jsx'
import LoginPage from './pages/LoginPage.jsx'
import RegisterPage from './pages/RegisterPage.jsx'

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <HomePage />
          </ProtectedRoute>
        }
      />
    </Routes>
  )
}

Create frontend\src\main.jsx:

jsx
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import App from './App.jsx'
import { AuthProvider } from './auth.jsx'
import './index.css'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <AuthProvider>
        <App />
      </AuthProvider>
    </BrowserRouter>
  </StrictMode>,
)

Run the tests:

powershell
npm test

You should see 9 passed (7 API client tests and 2 login page tests).

Now try it for real. You need two terminals, one per server.

Terminal 1 (backend folder, venv active): uvicorn app.main:app --reload
Terminal 2 (this frontend folder): npm run dev

Open http://localhost:5173. You should be sent to the login page. Click "Create an account", register, and you should land on the home page. Refresh the page and you should still be logged in. Click "Log out" and you should return to the login page.

Commit and push:

powershell
cd ..
git add .
git commit -m "feat: add the API client, auth state, login and register pages" -m "GREEN: the API client adds the saved token, skips empty search values but keeps zero and turns every failure into a readable error. The auth provider restores the session from the saved token and offers login, register and logout. Added styled login and register pages, a protected route and a placeholder home page. Used an AI assistant to write the code." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"All network calls go through one function, request. It adds the token, turns errors into readable messages and announces an expired login, so no page repeats that logic. The tests mock fetch, so they run without a server."
"The login token is kept in localStorage, which survives a page refresh. The trade-off is that a script injected into the page could read it. An httpOnly cookie is safer, but it needs backend changes and CSRF protection, so for this project I chose the simpler option and I can explain why."
"AuthProvider is the one place that knows who is logged in. Pages ask useAuth(), and ProtectedRoute sends logged-out users to the login page."
"The API client skips empty search values but keeps 0. I made the same choice in the backend price filter, where a plain if value check would have ignored a price of zero."
"The 401 handling is event-based. If a saved token stops working, the client announces auth:expired, and the auth provider logs the user out wherever they are."

Time check: that is the foundation. Say "next" for frontend batch 2: the events dashboard with search and filters, and the Book button with a ticket count dialog.

if in frontend test is optional then skip the test

Understood, no more frontend tests. The 9 tests from batch 1 are already committed and pass, so leave them in. They don't need maintenance, and the assignment only asks for TDD "especially for the backend logic".

Frontend batch 2: events dashboard, search and booking

This is one commit. You need to replace one block and add six new files. Run all commands from the frontend folder.

1. Replace the api object at the bottom of src\api.js

Find export const api = { and replace that whole block, down to its closing }, with this:

js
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

I added every call the later pages need, so batch 3 won't touch this file again.

2. New files

src\constants.js:

js
export const CATEGORIES = ['concert', 'conference', 'sports', 'theatre']

export const CATEGORY_STYLES = {
  concert: 'bg-purple-100 text-purple-700',
  conference: 'bg-blue-100 text-blue-700',
  sports: 'bg-green-100 text-green-700',
  theatre: 'bg-rose-100 text-rose-700',
}

src\format.js:

js
const priceFormat = new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
  minimumFractionDigits: 0,
  maximumFractionDigits: 2,
})

export const formatPrice = (price) => (price === 0 ? 'Free' : priceFormat.format(price))

export const formatDateTime = (iso) =>
  new Date(iso).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' })

export const hasStarted = (iso) => new Date(iso) <= new Date()

src\components\Navbar.jsx:

jsx
import { NavLink } from 'react-router-dom'
import { useAuth } from '../auth.jsx'

const linkClass = ({ isActive }) =>
  `rounded-lg px-3 py-2 text-sm font-medium transition ${
    isActive ? 'bg-indigo-50 text-indigo-700' : 'text-slate-600 hover:bg-slate-100'
  }`

export default function Navbar() {
  const { user, logout } = useAuth()

  return (
    <header className="sticky top-0 z-10 border-b border-slate-200 bg-white/90 backdrop-blur">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 py-3">
        <div className="flex flex-wrap items-center gap-1">
          <span className="mr-3 text-lg font-bold text-indigo-600">🎟️ EventHub</span>
          <NavLink to="/" end className={linkClass}>
            Events
          </NavLink>
          <NavLink to="/bookings" className={linkClass}>
            My Bookings
          </NavLink>
          {user.role === 'admin' && (
            <NavLink to="/admin" className={linkClass}>
              Admin
            </NavLink>
          )}
        </div>
        <div className="flex items-center gap-3 text-sm">
          <span className="text-slate-600">
            {user.name}
            {user.role === 'admin' && (
              <span className="ml-2 rounded-full bg-amber-100 px-2 py-0.5 text-xs font-semibold text-amber-700">
                admin
              </span>
            )}
          </span>
          <button
            onClick={logout}
            className="rounded-lg border border-slate-300 px-3 py-1.5 font-medium text-slate-700 hover:bg-slate-100"
          >
            Log out
          </button>
        </div>
      </div>
    </header>
  )
}

src\components\Layout.jsx:

jsx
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

src\components\EventCard.jsx:

jsx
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

src\components\BookDialog.jsx:

jsx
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
3. Replace two files

Replace src\pages\HomePage.jsx:

jsx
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

Replace src\App.jsx:

jsx
import { Link, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout.jsx'
import ProtectedRoute from './components/ProtectedRoute.jsx'
import HomePage from './pages/HomePage.jsx'
import LoginPage from './pages/LoginPage.jsx'
import RegisterPage from './pages/RegisterPage.jsx'

function NotFound() {
  return (
    <div className="p-12 text-center">
      <h1 className="text-2xl font-bold">Page not found</h1>
      <Link to="/" className="mt-4 inline-block font-semibold text-indigo-600 hover:underline">
        Back to events
      </Link>
    </div>
  )
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route
        element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }
      >
        <Route path="/" element={<HomePage />} />
      </Route>
      <Route path="*" element={<NotFound />} />
    </Routes>
  )
}
4. Try it

Keep both servers running (uvicorn and npm run dev). You have no events yet, and the admin screens come in the next batch. For now, create one through the API docs:

Make yourself an admin (backend folder, venv active): python -m scripts.make_admin your@email.com
Open http://localhost:8000/docs, run POST /api/auth/login, and copy the access_token.
Click Authorize at the top, paste the token, then run POST /api/events with a future date.

Then open http://localhost:5173. You should see the event card, and the filters should narrow the list as you type. Click Book tickets, choose a count and confirm. A green message should appear, and the seat count should drop.

Commit and push:

powershell
cd ..
git add .
git commit -m "feat: add the events dashboard with search, filters and booking" -m "Added the navigation bar and layout, event cards that disable the Book button when an event is sold out or has started, search and filters for name, venue, category, price range and date range that refresh as the user types, and a dialog to choose the number of tickets with a live total. No frontend tests for this part, since they are optional in the assignment. Used an AI assistant to write the code." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push

How to explain it in the interview:

"The filters call the search endpoint after a short pause, so typing a word costs one request and not one per letter. If an older request finishes after a newer one, I ignore it, so the screen never shows stale results."
"The Book button is disabled when the event is sold out or has started, as the assignment asks. But the server enforces the same rules, so the button is only a convenience."
"The dialog limits the count to the seats left and shows a live total. The total is only for display, and the server calculates the real price."
"After a booking I reload the list, so the seat count on the card is the real number from the server."

Say "next" for frontend batch 3: the My Bookings page with Cancel, and the admin screens to add, edit and delete events and add seats.

PS C:\Users\[REDACTED]\Downloads\event-ticket-booking\frontend> npm run dev > event-ticket-booking-frontend@0.1.0 dev > vite VITE v8.4.2 ready in 1029 ms ➜ Local: http://localhost:5173/ ➜ Network: use --host to expose ➜ press h + enter to show h
PASTED

The error means Vite can't find src\api.js. The dev server started fine, and auth.jsx exists, but api.js was never created in this folder. It was probably missed during batch 1, or saved under another name such as api.js.txt or in a different folder.

1. Create api.js from the terminal

Run this from the frontend folder. It writes the complete file, including the booking, event and admin calls that batches 2 and 3 need, so you don't need to edit it by hand:

powershell
$content = @'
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
'@
[System.IO.File]::WriteAllText("$PWD\src\api.js", $content)

If a stray src\api.js.txt exists, delete it so it doesn't confuse you later.

2. Check that no other file is missing

This prints only the files that don't exist. Running it now saves you one error at a time:

powershell
'src\api.js','src\auth.jsx','src\constants.js','src\format.js','src\App.jsx','src\main.jsx','src\index.css','src\components\AuthCard.jsx','src\components\Field.jsx','src\components\ProtectedRoute.jsx','src\components\Navbar.jsx','src\components\Layout.jsx','src\components\EventCard.jsx','src\components\BookDialog.jsx','src\pages\LoginPage.jsx','src\pages\RegisterPage.jsx','src\pages\HomePage.jsx' | Where-Object { -not (Test-Path $_) }

An empty result means everything is there. If it prints names, create those files from my batch 1 and batch 2 messages, and tell me if you want any of them pasted again.

3. Check that it works

The dev server reloads by itself, so refresh http://localhost:5173. You should see the login page with no red errors in the terminal.

Then confirm the earlier tests still pass, since api.js is what they test:

powershell
npm test

You should see 9 passed.

If the browser still shows an error, paste the new terminal output and I'll fix it. Once the dashboard works, commit batch 2 with the commit command from my last message, then say "next" for frontend batch 3: My Bookings and the admin screens.

The dashboard is working: navbar, hero banner and filters all render with your login (lalit). There is no Admin link yet because your account is a normal user, so we'll fix that first.

1. Commit batch 2
powershell
cd C:\Users\[REDACTED]\Downloads\event-ticket-booking
git add .
git commit -m "feat: add the events dashboard with search, filters and booking" -m "Added the navigation bar and layout, event cards that disable the Book button when an event is sold out or has started, search and filters for name, venue, category, price range and date range that refresh as the user types, and a dialog to choose the number of tickets with a live total. No frontend tests for this part, since they are optional in the assignment. Used an AI assistant to write the code." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push
cd frontend
2. Make your account an admin

In the backend folder (venv active), using the email you registered with:

powershell
python -m scripts.make_admin your@email.com

Refresh the browser. The Admin link will appear once batch 3 below is in.

Frontend batch 3: My Bookings and the admin screens

All commands run from the frontend folder. No tests, as agreed.

src\components\Modal.jsx:

jsx
import { useEffect } from 'react'

/** A pop-up window. Clicking outside it or pressing Escape closes it. */
export default function Modal({ title, onClose, children }) {
  useEffect(() => {
    const onKey = (event) => event.key === 'Escape' && onClose()
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [onClose])

  return (
    <div
      className="fixed inset-0 z-20 flex items-center justify-center overflow-y-auto bg-slate-900/60 px-4 py-6"
      onClick={onClose}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-label={title}
        className="w-full max-w-md rounded-2xl bg-white p-6 shadow-2xl"
        onClick={(event) => event.stopPropagation()}
      >
        <h2 className="mb-4 text-xl font-bold text-slate-900">{title}</h2>
        {children}
      </div>
    </div>
  )
}

src\components\AdminRoute.jsx:

jsx
import { Navigate } from 'react-router-dom'
import { useAuth } from '../auth.jsx'

/** Shows the page only to admins. Everyone else goes back to the events page. */
export default function AdminRoute({ children }) {
  const { user } = useAuth()

  if (user?.role !== 'admin') return <Navigate to="/" replace />
  return children
}

src\components\EventForm.jsx:

jsx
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

src\pages\BookingsPage.jsx:

jsx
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

src\pages\AdminPage.jsx:

jsx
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

Replace src\App.jsx:

jsx
import { Link, Route, Routes } from 'react-router-dom'
import AdminRoute from './components/AdminRoute.jsx'
import Layout from './components/Layout.jsx'
import ProtectedRoute from './components/ProtectedRoute.jsx'
import AdminPage from './pages/AdminPage.jsx'
import BookingsPage from './pages/BookingsPage.jsx'
import HomePage from './pages/HomePage.jsx'
import LoginPage from './pages/LoginPage.jsx'
import RegisterPage from './pages/RegisterPage.jsx'

function NotFound() {
  return (
    <div className="p-12 text-center">
      <h1 className="text-2xl font-bold">Page not found</h1>
      <Link to="/" className="mt-4 inline-block font-semibold text-indigo-600 hover:underline">
        Back to events
      </Link>
    </div>
  )
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route
        element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }
      >
        <Route path="/" element={<HomePage />} />
        <Route path="/bookings" element={<BookingsPage />} />
        <Route
          path="/admin"
          element={
            <AdminRoute>
              <AdminPage />
            </AdminRoute>
          }
        />
      </Route>
      <Route path="*" element={<NotFound />} />
    </Routes>
  )
}
Try it (5 minutes)

Refresh http://localhost:5173, then:

Click Admin and + Add event. Create one with a future date and about 20 seats.
Go to Events and click Book tickets. The seat count should drop.
Open My Bookings, click Cancel booking, and check the seats come back on the Events page.
On Admin, try Delete on an event with a booking. You should see "Event has bookings and cannot be deleted".

Admin only lists upcoming events, as the API's event list does. That is a known limitation, and worth a line in the README.

Commit and push:

powershell
cd ..
git add .
git commit -m "feat: add My Bookings and the admin screens" -m "Added the My Bookings page, where Cancel only shows for confirmed bookings whose event has not started, and an admin-only page to add, edit and delete events and to add seats, with the server's error messages shown to the admin. Non-admins are sent back to the events page. No frontend tests for this part, since they are optional in the assignment. Used an AI assistant to write the code." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push
What's left before 10pm

Say "next" and I'll give you the final batch:

Coverage report: pytest --cov=app and where to save the output.
README.md with setup steps, screenshots list, the test report and the "My AI Usage" section (mandatory, so it can't be skipped).
Final checks: the prompts/ folder, .env not committed, and git bundle or GitHub link.

Deployment is optional, so only do it if you have time left after those three.

4:20:34 pm [vite] (client) Pre-transform error: Failed to resolve import "./Modal.jsx" from "src/components/EventForm.jsx". Does the file exist?
  Plugin: vite:import-analysis
  File: C:/Users/[REDACTED]/Downloads/event-ticket-booking/frontend/src/components/EventForm.jsx:5:18
  3  |  import { CATEGORIES } from "../constants.js";       
  4  |  import Field from "./Field.jsx";
  5  |  import Modal from "./Modal.jsx";
     |                     ^
  6  |  var _jsxFileName = "C:/Users/[REDACTED]/Downloads/event-ticket-booking/frontend/src/components/EventForm.jsx";       
  7  |  import { jsxDEV as _jsxDEV } from "react/jsx-dev-runtime"; (x5)

src\components\Modal.jsx is missing, the same kind of problem as api.js earlier. EventForm.jsx imports it, and the file wasn't created or was saved somewhere else. Create it from the terminal, in the frontend folder:

powershell
$content = @'
import { useEffect } from 'react'

/** A pop-up window. Clicking outside it or pressing Escape closes it. */
export default function Modal({ title, onClose, children }) {
  useEffect(() => {
    const onKey = (event) => event.key === 'Escape' && onClose()
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [onClose])

  return (
    <div
      className="fixed inset-0 z-20 flex items-center justify-center overflow-y-auto bg-slate-900/60 px-4 py-6"
      onClick={onClose}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-label={title}
        className="w-full max-w-md rounded-2xl bg-white p-6 shadow-2xl"
        onClick={(event) => event.stopPropagation()}
      >
        <h2 className="mb-4 text-xl font-bold text-slate-900">{title}</h2>
        {children}
      </div>
    </div>
  )
}
'@
[System.IO.File]::WriteAllText("$PWD\src\components\Modal.jsx", $content)

Then check that no other file from batches 1 to 3 is missing. This prints only the missing ones, so an empty result means you're done:

powershell
'src\api.js','src\auth.jsx','src\constants.js','src\format.js','src\App.jsx','src\main.jsx','src\index.css','src\components\AuthCard.jsx','src\components\Field.jsx','src\components\ProtectedRoute.jsx','src\components\AdminRoute.jsx','src\components\Navbar.jsx','src\components\Layout.jsx','src\components\EventCard.jsx','src\components\BookDialog.jsx','src\components\EventForm.jsx','src\components\Modal.jsx','src\pages\LoginPage.jsx','src\pages\RegisterPage.jsx','src\pages\HomePage.jsx','src\pages\BookingsPage.jsx','src\pages\AdminPage.jsx' | Where-Object { -not (Test-Path $_) }

If it lists a name, send me the name and I'll give you that file in a paste-ready command. If it prints nothing, refresh http://localhost:5173, and the error in the terminal should be gone.

If a file is in the wrong folder, Get-ChildItem -Recurse -Filter Modal.jsx from the frontend folder shows where it ended up. Move it into src\components.

Once the Admin page loads, run the 5-minute check from my last message, then commit with the batch 3 command. Then say "next" for the final batch: coverage, README with "My AI Usage", and the submission checks.

provide a add event details :

Use these for the + Add event form on the Admin page. Every date is in the future, every code is unique, and every category is one of the four in the dropdown. The mix of values also lets you test each feature in the app.

Code	Name	Venue	Category	Date and time	Price (₹)	Seats
CON001	Arijit Singh Live	Jawaharlal Nehru Stadium, Delhi	concert	2027-01-24 19:00	2500	200
CON002	Indie Night Under the Stars	Phoenix Arena, Mumbai	concert	2027-02-14 20:00	1200	120
CNF001	DevSummit India 2027	Bangalore International Centre	conference	2027-02-05 09:30	3000	150
SPT001	IPL Fan Fest Cricket Match	Narendra Modi Stadium, Ahmedabad	sports	2027-03-08 15:00	800	300
THR001	Hamlet: A Modern Retelling	Prithvi Theatre, Mumbai	theatre	2027-02-20 18:30	600	80
FRE001	Open Mic Evening	City Library Hall, Dehradun	theatre	2027-01-31 17:00	0	50
SLD001	Last Few Tickets Workshop	Innovation Hub, Pune	conference	2027-02-27 10:00	500	3

What each one tests:

FRE001 has a price of 0. The card should show "Free", and the booking total should show "Free".
SLD001 has only 3 seats. Book 3 tickets and the card becomes "Sold out" with a disabled button, and a fourth booking attempt shows the server's error. Then use + Seats on the Admin page to add seats back.
CON001 is a good one for the price filter (try 1000 to 3000) and the date filter (from 2027-01-20 to 2027-02-10).
Different categories let you check the category filter and the coloured badges.
Adding a second event with an existing code, for example CON001 again, shows "Event code already exists".

For the README screenshots, a few of these events plus one booking and one cancelled booking will make good pictures.

Say "next" for the final batch: the coverage report, the README with the mandatory "My AI Usage" section, and the submission checks.

next

Final batch: reports, README and submission

Run these from the repo root, C:\Users\[REDACTED]\Downloads\event-ticket-booking, unless a step says otherwise. Do them in order. The README is the only long part, and I've written it for you.

1. Test reports and coverage
powershell
mkdir docs\screenshots

cd backend
pip freeze > requirements.txt
pytest --cov=app --cov-report=term-missing 2>&1 | Out-File -Encoding utf8 ..\docs\backend-test-report.txt
cd ..\frontend
npm test 2>&1 | Out-File -Encoding utf8 ..\docs\frontend-test-report.txt
cd ..

Get-Content docs\backend-test-report.txt | Select-Object -Last 40

The last command shows the end of the backend report: 97 passed and the coverage table. Note the TOTAL coverage % for the README. pip freeze makes sure pytest-cov is in requirements.txt.

powershell
git add .
git commit -m "docs: add backend and frontend test reports" -m "Saved the pytest output with the coverage table and the Vitest output as text files in docs/. Used an AI assistant to suggest the commands." -m "Co-authored-by: Claude <noreply@anthropic.com>"
2. Screenshots

Take these 8 with your own data, and save them in docs\screenshots\ with exactly these names, so the README links work:

File name	What to show
01-login.png	Login page
02-register.png	Register page
03-events.png	Events dashboard with several events
04-search.png	Dashboard with a filter applied (for example a price range)
05-book.png	The Book dialog with a ticket count and total
06-my-bookings.png	My Bookings with one confirmed and one cancelled booking
07-admin.png	The Admin table
08-add-event.png	The Add event form
3. README.md

Create README.md in the repo root with the content below. Replace the three things marked <<...>>.

markdown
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
4. Commit the README
powershell
git add .
git commit -m "docs: add README with setup, screenshots, test report and AI usage" -m "Explains the project and the design decisions, how to run the backend and frontend, the API, the test results and known limitations, and includes the My AI Usage section. Used an AI assistant to draft it." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push
5. Final checks (10 minutes)
powershell
git status
git ls-files | Select-String "\.env$"
git log --oneline | Select-Object -First 15
git status should say the working tree is clean.
The second command must print nothing. If it prints a path, your real .env is committed, so tell me at once.
The log should show your test commits before the code commits.

Then check these by hand:

prompts/claude-chat.md holds the full conversation, including this last part, copied exactly. Redact only secrets and local paths. Search the file for the Supabase address and project id you pasted earlier (supabase, szlkx), your MongoDB connection string, any password and the JWT secret, and replace them with [REDACTED]. If you changed it, commit it again with the commit command I gave you before.
The fresh repository rule: the first commit must be dated after you got the assessment. Check with git log --reverse --format="%ad %s" | Select-Object -First 1.
Never rewrite history. No squash and no --amend.
The screenshots show in the README on GitHub, so open the repo page and look at it once.
6. Submit

Option 1, GitHub: make the repository public and send the link.

Option 2, bundle, from the repo root:

powershell
git bundle create Lalit-Mohan.bundle --all
git bundle verify Lalit-Mohan.bundle

It must say the bundle is okay. Upload that file at the link in the assessment email. Anything not committed is not included, so check git status first.

Skip the deployment, since it's optional and you have a deadline. If you have a spare hour after everything above is done, tell me and I'll walk you through deploying the API on Render and the frontend on Vercel.

If any command fails, paste the output and I'll fix it right away. Good luck!

according to assesment how to add the ai used create the both backend and frontend .md file and where i save in github

The assessment asks for two separate things. Neither is a backend or frontend .md file.

1. The "My AI Usage" section goes in README.md

This is a section inside the README at the repo root. It must describe which AI tools you used, how you used them, and your reflection. I already wrote it for you in the final batch, so you only need to fill in the reflection.

2. The chat history goes in a prompts/ folder at the repo root

The assessment says to put your AI chat history in a prompts/ folder at the root, exactly as your tool saves it, and to include every session. It also says "do not summarise, edit or convert it", so don't split the conversation into a backend file and a frontend file. Splitting is editing, and edited history may be rejected. You used one Claude chat for the whole project, so you need one file. The only reason to add more files is another AI tool or a separate chat session. Each of those gets its own file in prompts/.

event-ticket-booking/
├── README.md              ← "My AI Usage" section is here
├── prompts/
│   └── claude-chat.md     ← the full chat history
├── backend/
├── frontend/
└── docs/
How to fill prompts/claude-chat.md

The assessment accepts two forms: the exported text, or public share links. The easiest way is to do both.

Share link: in claude.ai, open this chat and click Share, then create the public link. If it offers to update an existing snapshot, do that after our last message, so the link includes everything. Otherwise create a new link and use that one.
Pasted copy: select the whole conversation on the page, copy it, and paste it into the file below the link, exactly as it is.

From the repo root:

powershell
mkdir prompts
@'
# AI chat history

Tool: Claude (Anthropic), claude.ai chat. One session, used for the whole project (backend, frontend, tests and README).

Public share link: PASTE-YOUR-SHARE-LINK-HERE

The full conversation, unedited, follows.

---

'@ | Set-Content -Path prompts\claude-chat.md -Encoding utf8

Then open prompts\claude-chat.md, replace the link placeholder, and paste the whole conversation under the line of dashes.

Before you commit: remove secrets

The assessment allows redacting only credentials, personal information and local file paths. Search the file for these and replace each match with [REDACTED]:

the Supabase address and project id you pasted earlier (supabase, szlkx)
any real password or MongoDB connection string
your JWT secret key
paths like C:\Users\[REDACTED]\...

A share link can't be edited. If the chat contains a real password, rely on the redacted pasted copy and remove it from the link, or tell me and I'll help you decide.

Commit it
powershell
git add prompts/claude-chat.md
git commit -m "docs: add AI chat history for the assessment" -m "Full, unedited copy of the Claude conversation used to plan and build this project, with a public share link, as the assignment requires. Used an AI assistant throughout." -m "Co-authored-by: Claude <noreply@anthropic.com>"
git push