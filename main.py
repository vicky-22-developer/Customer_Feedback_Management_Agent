from fastapi.responses import FileResponse
import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel,Field

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
INDEX_PATH = os.path.join(PROJECT_DIR, "Frontend", "index.html")
DASHBOARD_PATH = os.path.join(PROJECT_DIR, "Frontend", "dashboard.html")

class FeedbackData(BaseModel):
    customer_name: str
    rating:int = Field(..., ge=1, le=5, description="Rating must be between 1 and 5")
    category: str
    customer_comments: str

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
@app.get("/index.html")
def home():
    return FileResponse(INDEX_PATH)
@app.get("/test-db")
def test_db():
    try:
        supabase.table("customer_feedback").select("id").limit(1).execute()
        return {
            "status": "success",
            "message": "Supabase connected successfully!"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
@app.post("/webhook")
async def webhook(data: dict):

    parameters = data.get("sessionInfo", {}).get("parameters", {})

    customer_name = parameters.get("customer_name", "")
    rating = parameters.get("rating", "")
    category = parameters.get("category", "")
    comments = parameters.get("customer_comments", "")
    supabase.table("customer_feedback").insert({
        "customer_name": customer_name,
        "rating": int(rating),
        "category": category,
        "comments": comments
    }).execute()
    response_text = (
        f"Thank you {customer_name}! "
        "Your feedback has been received successfully."
    )

    return {
        "fulfillmentResponse": {
            "messages": [
                {
                    "text": {
                        "text": [response_text]
                    }
                }
            ]
        }
    }
@app.post("/feedback")
async def submit_feedback(feedback: FeedbackData):
    try:
        result = supabase.table("customer_feedback").insert({
            "customer_name": feedback.customer_name,
            "rating": feedback.rating,
            "category": feedback.category,
            "comments": feedback.customer_comments
        }).execute()

        return {
            "status": "success",
            "message": "Feedback submitted successfully!"
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
@app.get("/dashboard.html")
async def dashboard():
    return FileResponse(DASHBOARD_PATH)
@app.get("/feedback")
async def get_feedback():
    try:
        result = supabase.table("customer_feedback").select("*").order("created_at", desc=True).execute()
        return {
            "status": "success",
            "data": result.data
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }