# AI Usage Monitor

A dashboard that tracks the cost, speed and errors of AI requests.

Live demo: https://ai-usage-monitor-sooty.vercel.app

The server runs on a free plan, so the first load can take about a minute.

## Screenshots

![Dashboard](screenshots/dashboard.png)

![Recent requests](screenshots/requests.png)

## Features

- Logs every request with its response time, token count, estimated cost and status
- Shows total requests, average and 95th percentile response time, cost and failure rate
- Charts requests and cost per day
- Sends test prompts from the browser
- Limits the number of requests per day to protect the API quota

## Built with

- Python, FastAPI and PostgreSQL (Neon)
- React, TypeScript, Vite and Recharts
- Google Gemini API
- Hosted on Render and Vercel

## Run locally

Create `backend/.env`:

```
DATABASE_URL=your PostgreSQL connection string
GEMINI_API_KEY=your Gemini API key
```

Start the backend:

```
cd backend
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn main:app
```

Start the frontend in a second terminal:

```
cd frontend
npm install
npm run dev
```

To add sample data, run this from the `backend` folder:

```
.venv\Scripts\python send_samples.py
```