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

## Deploy (Hugging Face Spaces - free alternative to Railway)

Hugging Face Spaces gives you a free CPU tier with 16GB RAM, which comfortably
fits rembg. Setup:

1. Go to huggingface.co, sign up/log in, then click your profile -> **New Space**.
2. Give it a name (e.g. `rush-id-bg-remover`), choose **Docker** as the SDK,
   pick a blank Docker template, and set visibility to Public or Private
   (Private still works fine for calling it from your frontend).
3. Hugging Face gives you a git URL for the new Space, e.g.
   `https://huggingface.co/spaces/your-username/rush-id-bg-remover`
4. In this `backend/` folder, point git at that Space instead of GitHub:
   ```
   git remote set-url origin https://huggingface.co/spaces/your-username/rush-id-bg-remover
   ```
   (or `git remote add hf <url>` if you want to keep pushing to GitHub too)
5. Push: `git push origin main` (you may be prompted to log in with a
   Hugging Face access token instead of a password - generate one under
   Settings -> Access Tokens on huggingface.co).
6. Your Space will show "Building", then "Running" once the Docker image
   finishes installing rembg's dependencies (can take a few minutes the
   first time). Your API is now live at:
   ```
   https://your-username-rush-id-bg-remover.hf.space/remove-bg
   ```
7. Set that URL (with `/remove-bg` on the end) as
   `NEXT_PUBLIC_BG_REMOVE_API_URL` in your frontend's `.env.local`.

Note: like Railway's free tier, a Space on the free CPU tier sleeps after a
period of inactivity and takes ~30-60 seconds to wake up on the next request.

## Deploy (Railway - alternative)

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
