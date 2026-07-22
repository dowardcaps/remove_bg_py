"""
DS Prints - Rush ID Background Remover API
--------------------------------------------
FastAPI service that strips the background from an uploaded photo
using rembg and returns a transparent PNG.

Run locally:
    pip install -r requirements.txt
    uvicorn main:app --reload --port 8000

Deploy: Railway, Render, or Fly.io (NOT Vercel - onnxruntime/rembg
are too heavy for Vercel's serverless functions).
"""

import io
import os

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from rembg import remove, new_session
from PIL import Image

app = FastAPI(title="DS Prints Rush ID Background Remover")

# Allow the Next.js frontend to call this API.
# In production, set ALLOWED_ORIGINS to your actual frontend URL(s),
# comma-separated, via an environment variable.
allowed_origins = os.getenv("ALLOWED_ORIGINS", "*").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# "u2net_human_seg" is tuned for people/portraits, which fits ID photos
# better than the general-purpose "u2net" model. Loaded once at startup
# so requests don't pay the model-load cost every time.
SESSION = new_session("u2net_human_seg")

MAX_FILE_SIZE_MB = 15
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}


@app.get("/")
def health_check():
    return {"status": "ok", "service": "rush-id-bg-remover"}


@app.post("/remove-bg")
async def remove_bg(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {file.content_type}. Use JPEG, PNG, or WebP.",
        )

    input_bytes = await file.read()

    if len(input_bytes) > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Max size is {MAX_FILE_SIZE_MB}MB.",
        )

    try:
        # Validate it's actually a readable image before processing
        Image.open(io.BytesIO(input_bytes)).verify()
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read image file.")

    try:
        output_bytes = remove(input_bytes, session=SESSION)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Background removal failed: {exc}")

    return Response(content=output_bytes, media_type="image/png")
