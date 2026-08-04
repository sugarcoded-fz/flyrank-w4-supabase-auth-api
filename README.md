# Auth API

A secured API using Supabase Auth for user accounts, login, logout, and
protected routes — built on top of the CRUD API from earlier weeks.

## What this is

Users can sign up, log in, and access protected endpoints using a JWT
issued by Supabase. Supabase handles password hashing and token signing;
this API's job is to verify the tokens it hands back and guard routes
accordingly.

## Setup

1. Create a free project at [supabase.com](https://supabase.com)
2. Copy your Project URL and `anon` key from Project Settings → API
3. Copy `.env.example` to `.env` and fill in your values
4. Turn off "Confirm email" under Authentication → Providers → Email
   (practice projects only — leave this on in production)

## Run it

\`\`\`bash
python3 -m venv venv
source venv/bin/activate
pip install supabase python-dotenv fastapi pydantic
uvicorn main:app --reload
\`\`\`

Server: http://localhost:8000
Docs: http://localhost:8000/docs

## Endpoints

| Method | Path                  | Auth required          | Success | Errors   |
|--------|-----------------------|-------------------------|---------|----------|
| POST   | /auth/signup          | none                    | 201     | 400      |
| POST   | /auth/login           | none                    | 200     | 400, 401 |
| POST   | /auth/logout          | Bearer token            | 204     | 401      |
| GET    | /protected/profile    | Bearer token            | 200     | 401      |
| GET    | /protected/dashboard  | Bearer token            | 200     | 401      |
| GET    | /public/info          | none                    | 200     | —        |

## Example request

\`\`\`bash
curl -i -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'
\`\`\`

![Curl Screenshot](images/curl.png)

## Swagger UI

![Swagger UI](images/swagger.jpeg)

## Design notes

- Supabase handles all password hashing and token signing — this API
  never touches raw passwords or implements crypto itself.
- Token verification (`get_current_user`) is a single reusable FastAPI
  dependency, applied to every protected route via `Depends()`.
- `401` means "I don't know who you are" (missing/invalid/expired
  token). No `403` case is implemented yet — that would mean "I know
  who you are, and you're still not allowed" (e.g. an admin-only route).