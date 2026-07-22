# DS Prints Rush ID - Background Remover API

FastAPI + rembg service. Takes a photo, returns a transparent PNG with the
background removed.

## Run locally

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

First run will download the `u2net_human_seg` model (~170MB) automatically.
Test it:

```bash
curl -X POST http://localhost:8000/remove-bg \
  -F "file=@/path/to/photo.jpg" \
  --output result.png
```

## Deploy (Railway - easiest)

1. Push the `backend/` folder to a GitHub repo (or just this subfolder).
2. On Railway: New Project -> Deploy from GitHub repo.
3. Railway auto-detects Python. Set the start command:
   `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Add an environment variable `ALLOWED_ORIGINS` set to your Vercel
   frontend URL, e.g. `https://rush-id.yourdomain.com`
5. Once deployed, copy the Railway URL (e.g. `https://xxxx.up.railway.app`)
   - you'll need it for the frontend's `NEXT_PUBLIC_BG_REMOVE_API_URL`.

Render and Fly.io work the same way - just make sure the instance has at
least 1GB RAM (rembg's models are memory-hungry).

## Notes

- Model used: `u2net_human_seg`, tuned for people - better for ID photos
  than the general `u2net` model.
- Max upload size: 15MB (edit `MAX_FILE_SIZE_MB` in `main.py` to change).
- First request after a cold start will be slow (model load). Consider
  a low-traffic "keep warm" ping if your host spins down on idle.
