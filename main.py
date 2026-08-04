import os
from dotenv import load_dotenv
from supabase import create_client, Client
from fastapi import FastAPI

load_dotenv()

app = FastAPI()

supabase: Client = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_KEY"]
)

@app.get("/")
def read_root():
    return {"message": "Server running with Supabase"}