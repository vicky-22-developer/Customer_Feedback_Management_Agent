# Customer Feedback Management Agent

A voice-enabled customer feedback collection app. Customers talk to an AI assistant in the browser, which asks a few short questions and saves the answers to a database. A dashboard shows all collected feedback in one place.

Built with **FastAPI**, **Supabase** and the browser's **Web Speech API**, with an optional **Dialogflow CX** webhook integration.

---

## Features

- Voice-based interaction (speech recognition + text-to-speech)
- Customer name collection
- Experience question before rating
- Rating collection (1-5) with validation
- Feedback category selection (Support, Service, Product, Other)
- Customer comments collection
- Feedback storage in Supabase
- Dashboard to view all feedback with total count
- Text fallback ("Use text instead") if the microphone is unavailable
- Say "start over" at any point to restart the conversation
- Mute / unmute the AI voice
- Dialogflow CX webhook endpoint that stores feedback in the same database

## Technologies Used

- Python
- FastAPI (with Uvicorn and Pydantic)
- Supabase (PostgreSQL)
- Dialogflow CX (webhook integration)
- Web Speech API (SpeechRecognition + SpeechSynthesis)
- HTML
- CSS
- JavaScript

## Project Structure

```
Customer_Feedback_Agent/
├── Frontend/
│   ├── index.html        # Voice feedback page
│   └── dashboard.html    # Feedback dashboard
├── main.py               # FastAPI backend
├── requirements.txt      # Python dependencies
├── .env                  # Secrets (not committed)
└── .gitignore
```

## Getting Started

### Prerequisites

- Python 3.9+
- A [Supabase](https://supabase.com) project
- Google Chrome or Microsoft Edge (for speech recognition)

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd Customer_Feedback_Agent
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

If you don't have a `requirements.txt` yet, create one with:

```
fastapi
uvicorn
python-dotenv
supabase
```

### 4. Set up Supabase

Create a table named `customer_feedback` with these columns:

| Column | Type | Notes |
|--------|------|-------|
| `id` | int8 / uuid | Primary key, auto-generated |
| `customer_name` | text | |
| `rating` | int2 / int4 | 1 to 5 |
| `category` | text | Support, Service, Product or Other |
| `comments` | text | |
| `created_at` | timestamptz | Default: `now()` |

SQL example:

```sql
create table customer_feedback (
  id bigint generated always as identity primary key,
  customer_name text not null,
  rating int not null check (rating between 1 and 5),
  category text not null,
  comments text,
  created_at timestamptz default now()
);
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your-supabase-key
```

> **Security:** never commit `.env` or share your Supabase secret key. `.env` is already listed in `.gitignore`. If a key is ever exposed, regenerate it from the Supabase dashboard.

### 6. Run the server

```bash
uvicorn main:app --reload
```

The app runs at `http://127.0.0.1:8000`.

- Feedback page: <http://127.0.0.1:8000/>
- Dashboard: <http://127.0.0.1:8000/dashboard.html>
- API docs (Swagger UI): <http://127.0.0.1:8000/docs>

> Microphone access requires `localhost` / `127.0.0.1` or HTTPS. Open the app through the server URL above, not by double-clicking the HTML file.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` or `/index.html` | Serves the feedback page |
| GET | `/dashboard.html` | Serves the dashboard page |
| GET | `/feedback` | Returns all feedback, newest first |
| POST | `/feedback` | Saves a new feedback entry |
| POST | `/webhook` | Dialogflow CX webhook, saves feedback from session parameters |
| GET | `/test-db` | Checks the Supabase connection |

### POST `/feedback`

Request body:

```json
{
  "customer_name": "Vicky",
  "rating": 5,
  "category": "Support",
  "customer_comments": "The support team was very helpful"
}
```

Success response:

```json
{
  "status": "success",
  "message": "Feedback submitted successfully!"
}
```

### GET `/feedback`

```json
{
  "status": "success",
  "data": [
    {
      "id": 1,
      "customer_name": "Vicky",
      "rating": 5,
      "category": "Support",
      "comments": "The support team was very helpful",
      "created_at": "2026-12-05T13:09:20+00:00"
    }
  ]
}
```

### POST `/webhook` (Dialogflow CX)

Set this URL as the webhook in your Dialogflow CX agent (it must be publicly reachable, for example through a tunnel such as ngrok during development). The webhook reads these session parameters:

- `customer_name`
- `rating`
- `category`
- `customer_comments`

It saves them to `customer_feedback` and returns a thank-you message to the agent.

## How It Works

1. The customer opens the feedback page and taps the microphone.
2. The browser's speech recognition converts speech to text; the AI assistant replies using text-to-speech.
3. After the last question, the page sends the answers to `POST /feedback`.
4. FastAPI validates the data and inserts it into Supabase.
5. The dashboard calls `GET /feedback` and renders the results in a table.

## Known Limitations and Ideas for Improvement

- CORS currently allows all origins (`allow_origins=["*"]`). Restrict it before deploying to production.
- The frontend uses a hard-coded `http://127.0.0.1:8000` API URL. Change it when deploying.
- The dashboard inserts comments directly into HTML. Escape the values (or use `textContent`) to prevent XSS.
- The `/webhook` endpoint has no error handling; a missing or non-numeric `rating` will cause an error.
- No authentication on the dashboard or `GET /feedback`. Add a login before using real customer data.
- Possible additions: charts for average rating, filters by category, CSV export.

## Developer

Vicky Kumar Yadav

## License

Add your preferred license here (for example MIT).
