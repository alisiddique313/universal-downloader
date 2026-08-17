# GrabMedia — Universal Video & Audio Downloader

A production-ready web app for downloading publicly accessible video and audio
media. Paste a URL, pick a format, download the file — powered by a Next.js
frontend and a FastAPI backend using yt-dlp and FFmpeg.

> ⚖️ **Only download content you have permission to download, or content that
> is otherwise legally available for downloading.** This tool does not bypass
> logins, paywalls, DRM, or any other access control — it only processes
> publicly accessible media. See [Terms](frontend/app/terms/page.tsx) and
> [Privacy](frontend/app/privacy/page.tsx) for details.

---

## Tech Stack

**Frontend:** Next.js 15+ (App Router), TypeScript, Tailwind CSS, shadcn/ui-style
components, Lucide React, Framer Motion

**Backend:** Python 3.11+, FastAPI, yt-dlp, FFmpeg, background job workers,
polling-based progress reporting

```
Next.js → FastAPI → DownloaderService → yt-dlp → FFmpeg → Temp Storage → User Download
```

---

## Project Structure

```
universal-downloader/
├── frontend/            Next.js app (UI)
├── backend/              FastAPI app (API, yt-dlp, FFmpeg)
├── docker-compose.yml
└── README.md
```

See `backend/` and `frontend/` for detailed internal structure — each module
is documented inline.

---

## 1. Prerequisites

- **Node.js** 20+ and npm
- **Python** 3.11+
- **FFmpeg** installed and on your `PATH`
- (Optional) **Docker** and **Docker Compose**, for containerized setup

### Installing FFmpeg

**macOS (Homebrew):**
```bash
brew install ffmpeg
```

**Ubuntu / Debian:**
```bash
sudo apt-get update && sudo apt-get install -y ffmpeg
```

**Windows:**
1. Download a build from https://www.gyan.dev/ffmpeg/builds/ (the "essentials" zip is fine).
2. Extract it, e.g. to `C:\ffmpeg`.
3. Add `C:\ffmpeg\bin` to your `PATH` environment variable.
4. Open a new terminal and confirm with `ffmpeg -version`.

**Docker:** FFmpeg is installed automatically inside the backend image — no
manual setup needed.

---

## 2. Local Development Setup

### Backend

```bash
cd backend
python -m venv venv

# Activate the virtual environment
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows

pip install -r requirements.txt

cp .env.example .env            # adjust values if needed

uvicorn main:app --reload --port 8000
```

The API is now running at `http://localhost:8000`. Visit
`http://localhost:8000/api/health` to confirm it's up, and
`http://localhost:8000/docs` for interactive Swagger docs.

### Frontend

In a separate terminal:

```bash
cd frontend
npm install
cp .env.example .env.local      # points NEXT_PUBLIC_API_URL at the backend
npm run dev
```

Visit `http://localhost:3000`.

---

## 3. Environment Variables

### Backend (`backend/.env`)

| Variable | Default | Description |
|---|---|---|
| `BACKEND_HOST` | `0.0.0.0` | Host the API binds to |
| `BACKEND_PORT` | `8000` | Port the API binds to |
| `MAX_DOWNLOAD_SIZE_MB` | `500` | Maximum allowed file size |
| `MAX_CONCURRENT_JOBS` | `3` | Maximum simultaneous downloads |
| `JOB_EXPIRATION_MINUTES` | `30` | How long completed files are kept before auto-deletion |
| `MAX_JOB_PROCESSING_SECONDS` | `900` | Hard timeout per download job |
| `TEMP_DIR` | `./temp` | Working directory for in-progress downloads |
| `DOWNLOAD_DIR` | `./downloads` | Reserved for future use (persistent storage, if ever needed) |
| `CORS_ORIGINS` | `http://localhost:3000` | Comma-separated list of allowed frontend origins |

### Frontend (`frontend/.env.local`)

| Variable | Default | Description |
|---|---|---|
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | Base URL of the FastAPI backend |

Never commit real `.env` files — only `.env.example` files are checked in.

---

## 4. API Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/api/info` | Fetch metadata + available formats for a URL |
| `POST` | `/api/download` | Start a download job, returns a `job_id` |
| `GET` | `/api/download/{job_id}` | Poll job status/progress |
| `GET` | `/api/files/{job_id}` | Download the completed file |
| `DELETE` | `/api/download/{job_id}` | Cancel a job and delete its temp files |
| `GET` | `/api/health` | Health check |

Example:

```bash
curl -X POST http://localhost:8000/api/info \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/video"}'
```

Full interactive docs are available at `http://localhost:8000/docs` while the
backend is running.

---

## 5. Docker

Build and run the full stack with Docker Compose:

```bash
docker compose up --build
```

- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`

Stop with `docker compose down`. To change limits (file size, concurrency,
expiration), edit the `environment:` block in `docker-compose.yml` or supply
an `.env` file to Compose.

---

## 6. Testing the Flow

1. Start both the backend and frontend (locally or via Docker Compose).
2. Open `http://localhost:3000`.
3. Paste a public video URL (e.g. a YouTube link) and click **Download**.
4. Choose **Video** or **Audio**, pick a quality, and click the download
   button.
5. Watch the real-time progress bar; once complete, click **Download File**.

To sanity-check the backend directly:

```bash
curl http://localhost:8000/api/health
# {"status":"ok"}
```

---

## 7. Security Notes

- **SSRF protection:** all submitted URLs are validated and DNS-resolved
  before use; requests to `localhost`, loopback, link-local, and private IP
  ranges (`10.x.x.x`, `172.16.x.x`–`172.31.x.x`, `192.168.x.x`, etc.) are
  rejected.
- **No arbitrary commands:** FFmpeg is only ever invoked through fixed,
  validated yt-dlp postprocessors — no user input reaches a shell command.
- **Rate limiting:** per-IP limits are enforced on both `/api/info` and
  `/api/download`.
- **File size & time limits:** downloads are aborted if they exceed
  `MAX_DOWNLOAD_SIZE_MB` or `MAX_JOB_PROCESSING_SECONDS`.
- **Automatic cleanup:** a background task removes expired job directories
  every 60 seconds.
- **No credential handling:** the app never requests, stores, or uses a
  user's platform passwords, cookies, or auth tokens, and does not bypass
  DRM, logins, paywalls, or CAPTCHAs.
- **No stack traces leaked:** all unhandled exceptions are caught and
  returned as generic, user-safe error messages; details are only logged
  server-side.

---

## 8. Production Deployment

- Run `MAX_CONCURRENT_JOBS` and `MAX_DOWNLOAD_SIZE_MB` tuned to your server's
  resources — video processing is CPU/bandwidth intensive.
- Put the backend behind a reverse proxy (nginx, Caddy, etc.) with HTTPS
  termination, and set `CORS_ORIGINS` to your real frontend domain(s) only.
- The in-memory job store (`services/jobs.py`) is fine for a single backend
  instance. For a multi-instance/horizontally-scaled deployment, replace it
  with a shared store (e.g. Redis) — the `JobStore` interface is designed to
  be swapped out without touching the API layer.
- Mount `TEMP_DIR` on a disk with enough free space for
  `MAX_CONCURRENT_JOBS × MAX_DOWNLOAD_SIZE_MB`.
- Deploy the frontend to any Node-compatible host (Vercel, a container
  platform, etc.) with `NEXT_PUBLIC_API_URL` pointed at your backend's public
  URL.

---

## 9. Troubleshooting

| Problem | Likely cause / fix |
|---|---|
| `ffmpeg: command not found` | FFmpeg isn't installed or isn't on `PATH` — see step 1. |
| CORS errors in the browser console | `CORS_ORIGINS` in the backend `.env` doesn't include your frontend's URL. |
| "Unable to process this media" for every URL | The platform may have changed its site structure faster than yt-dlp — run `pip install -U yt-dlp` to get the latest extractors. |
| Downloads stuck at "queued" | `MAX_CONCURRENT_JOBS` may be maxed out — wait for a slot to free up, or raise the limit. |
| Large files fail | Increase `MAX_DOWNLOAD_SIZE_MB`, and make sure your disk has enough free space in `TEMP_DIR`. |
| 429 "Too many requests" | Rate limiter triggered — wait a minute, or adjust the limiter values in `backend/utils/security.py`. |

---

## Adding New Providers

The extraction logic is behind a `MediaProvider` interface
(`backend/providers/base.py`). To add a new source beyond yt-dlp's coverage,
implement `supports()`, `extract_info()`, and `download()` in a new file
under `backend/providers/`, then register it in
`backend/services/downloader.py` and `backend/services/metadata.py` — no
frontend changes required.
# universal-downloader
