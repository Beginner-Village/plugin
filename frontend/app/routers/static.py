from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates
import os

router = APIRouter()
templates = Jinja2Templates(directory="frontend/templates")

@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@router.get("/plugins", response_class=HTMLResponse) 
async def plugins_page(request: Request):
    return templates.TemplateResponse("plugins.html", {"request": request})

@router.get("/install", response_class=HTMLResponse)
async def install_page(request: Request):
    return templates.TemplateResponse("install.html", {"request": request})

@router.get("/monitor", response_class=HTMLResponse)
async def monitor_page(request: Request):
    return templates.TemplateResponse("monitor.html", {"request": request})

@router.get("/static/{file_path:path}")
async def static_files(file_path: str):
    file_location = f"frontend/static/{file_path}"
    if os.path.exists(file_location):
        return FileResponse(file_location)
    return {"error": "File not found"}