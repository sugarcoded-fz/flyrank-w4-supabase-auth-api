import os
from dotenv import load_dotenv
from supabase import create_client, Client
from fastapi import FastAPI, HTTPException, Header, Response
from pydantic import BaseModel
from fastapi import Depends
from fastapi.security import HTTPBearer

load_dotenv()

app = FastAPI()
security_scheme = HTTPBearer()


class AuthCredentials(BaseModel):
    email: str
    password: str

supabase: Client = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_KEY"]
)


def get_current_user(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Access token required")

    token = authorization.split(" ")[1]

    try:
        result = supabase.auth.get_user(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    if result is None or result.user is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return result.user


@app.get("/")
def read_root():
    return {"message": "Server running with Supabase"}

@app.get("/public/info", summary="Read public, open data")
def public_info():
    return {"message": "Welcome stranger! This info is public."}



@app.get("/protected/profile", summary="Read the logged-in user's profile")
def get_profile(user = Depends(get_current_user), _=Depends(security_scheme)):
    return {
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at
    }

@app.get("/protected/dashboard")
def get_dashboard(user = Depends(get_current_user), _=Depends(security_scheme)):
    return {"message": f"Welcome to your dashboard, {user.email}"}


@app.post("/auth/signup", status_code=201, summary="Create a new user account")
def signup(credentials: AuthCredentials):
    if not credentials.email.strip() or not credentials.password.strip():
        raise HTTPException(status_code=400, detail="Email and password are required")

    try:
        result = supabase.auth.sign_up({
            "email": credentials.email,
            "password": credentials.password
        })
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {"user": result.user}

@app.post("/auth/login", summary="Authenticate and receive a JWT")
def login(credentials: AuthCredentials):
    if not credentials.email.strip() or not credentials.password.strip():
        raise HTTPException(status_code=400, detail="Email and password are required")

    try:
        result = supabase.auth.sign_in_with_password({
            "email": credentials.email,
            "password": credentials.password
        })
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid login credentials")

    return {
        "access_token": result.session.access_token,
        "refresh_token": result.session.refresh_token
    }

@app.post("/auth/logout", status_code=204, summary="End the current session")
def logout(user = Depends(get_current_user), _=Depends(security_scheme)):
    supabase.auth.sign_out()
    return Response(status_code=204)

