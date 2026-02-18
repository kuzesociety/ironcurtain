from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.routes import router

app = FastAPI(title="Iron-Curtain API", version="1.0.0")

# Enable CORS for React frontend (dev on localhost:5173 usually)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all for MVP dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
import sys
from fastapi.templating import Jinja2Templates

app.include_router(router, prefix="/api")

# Path handling for PyInstaller
if getattr(sys, 'frozen', False):
    # If frozen, static files are in sys._MEIPASS/frontend
    base_dir = sys._MEIPASS
else:
    # If dev, static files are in project_root/frontend
    # We are in src/api/main.py -> ../../frontend
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

static_dir = os.path.join(base_dir, "frontend", "static")
templates_dir = os.path.join(base_dir, "frontend", "templates")

# Mount static files
app.mount("/static", StaticFiles(directory=static_dir), name="static")
templates = Jinja2Templates(directory=templates_dir)

@app.get("/")
async def read_index():
    return FileResponse(os.path.join(base_dir, "frontend", "index.html"))

@app.get("/health")
def health_check():
    return {"status": "operational", "system": "iron-curtain"}
