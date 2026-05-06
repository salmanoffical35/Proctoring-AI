# AI-Powered Smart Online Exam Proctoring System

Production-ready final year project using **FastAPI + OpenCV + MediaPipe + SQLite/Postgres-ready + Vanilla JS frontend**.

## Project Structure
- `backend/app`: API, auth, DB models, AI proctoring engine
- `frontend`: Login, exam capture UI, admin alert dashboard
- `tests`: API smoke tests
- `.github/workflows`: CI/CD pipeline

## Features
- JWT auth (student/admin)
- Start/end exam sessions
- Real-time webcam frame capture from browser
- AI cheating checks:
  - No face
  - Multiple faces
  - Looking away (head yaw proxy)
  - Suspicious posture/motion
- Risk scoring + timestamped alerts
- Admin monitoring dashboard

## Local Run
```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Frontend (new terminal)
cd frontend
python -m http.server 8080
```
Open: `http://localhost:8080`.

## Docker Run
```bash
docker compose up --build
```
Frontend: `http://localhost:8080`, API: `http://localhost:8000`.

## Deploy (Render + Vercel)
1. Push repo to GitHub.
2. Backend on Render:
   - New Web Service -> repo -> root `backend`
   - Build: `pip install -r requirements.txt`
   - Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Env: `SECRET_KEY`, `DATABASE_URL`, `CORS_ORIGINS`
3. Frontend on Vercel/Netlify:
   - Deploy `frontend/`
   - Set `localStorage.setItem('api','https://<render-url>/api')` in browser console once, or edit `frontend/js/app.js`.
4. GitHub Actions:
   - Add `RENDER_DEPLOY_HOOK` in repo secrets
   - On push to main, tests run then Render deploy hook fires.

## Security/Hardening
- HTTPS only in production
- Rotate JWT secret
- Add rate limiting + IP/device fingerprints
- Use Postgres for multi-user scaling
- Store immutable audit logs and snapshots in object storage

## GitHub Push Steps
```bash
git init
git remote add origin <your_repo_url>
git add .
git commit -m "feat: complete AI proctoring system"
git push -u origin main
```
