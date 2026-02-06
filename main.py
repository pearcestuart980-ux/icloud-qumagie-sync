from fastapi import FastAPI, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional
from icloud_client import iCloudClient
from qumagie_client import QuMagieClient
import os
from dotenv import load_dotenv
import asyncio

load_dotenv()

app = FastAPI(title="iCloud to QuMagie Migration Tool")

app.mount("/static", StaticFiles(directory="static"), name="static")

# Global client instances
icloud_instance: Optional[iCloudClient] = None
qumagie_instance: Optional[QuMagieClient] = None

class LoginRequest(BaseModel):
    apple_id: str
    password: str

class TwoFARequest(BaseModel):
    code: str

@app.post("/auth/login")
async def login(req: LoginRequest):
    global icloud_instance
    try:
        icloud_instance = iCloudClient(req.apple_id, req.password)
        status = icloud_instance.handle_2fa()
        return status
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/auth/2fa")
async def verify_2fa(req: TwoFARequest):
    if not icloud_instance:
        raise HTTPException(status_code=400, detail="Login required first")
    
    status = icloud_instance.handle_2fa(req.code)
    return status

@app.get("/icloud/albums")
async def get_icloud_albums():
    if not icloud_instance:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return {"albums": list(icloud_instance.get_albums())}

@app.get("/icloud/albums/{album_name}/dates")
async def get_album_dates(album_name: str):
    if not icloud_instance:
        raise HTTPException(status_code=401, detail="Unauthorized")
    try:
        # Note: This is a blocking call in pyicloud, ideally should be wrapped in threadpool
        dates = await asyncio.to_thread(icloud_instance.get_album_assets_by_date, album_name)
        return {"dates": dates}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- QuMagie Endpoints ---

@app.get("/qumagie/init")
async def init_qumagie(db_path: str = "/share/CACHEDEV1_DATA/.system/data/s01/gallery.db"):
    global qumagie_instance
    try:
        qumagie_instance = QuMagieClient(db_path)
        return {"status": "success", "db_path": db_path}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/qumagie/albums")
async def get_qumagie_albums():
    if not qumagie_instance:
        raise HTTPException(status_code=400, detail="QuMagie not initialized")
    return {"albums": qumagie_instance.get_albums()}

@app.get("/qumagie/albums/{album_id}/dates")
async def get_qumagie_album_dates(album_id: str):
    if not qumagie_instance:
        raise HTTPException(status_code=400, detail="QuMagie not initialized")
    return {"dates": qumagie_instance.get_album_assets_by_date(album_id)}

# --- Transfer Endpoints ---

class TransferRequest(BaseModel):
    source: str # "icloud" or "qumagie"
    target: str # "icloud" or "qumagie"
    album_id: str
    dates: List[str] # List of YYYY-MM-DD

@app.post("/transfer/start")
async def start_transfer(req: TransferRequest):
    if not icloud_instance or not qumagie_instance:
        raise HTTPException(status_code=400, detail="Both clients must be initialized")
    
    # In a real app, this would start a background task
    return {"status": "started", "message": f"Moving {len(req.dates)} dates from {req.source} to {req.target}"}

@app.get("/")
async def root():
    return {"message": "iCloud to QuMagie API is running"}
