import os
from fastapi import FastAPI, Request, HTTPException, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from app.database import get_supabase
import uvicorn

app = FastAPI(title="Number Manager")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="static")

class NumberCreate(BaseModel):
    value: int

@app.get("/", response_class=HTMLResponse)
async def read_index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/admin", response_class=HTMLResponse)
async def read_admin(request: Request):
    # Pass Supabase config to frontend for Realtime
    return templates.TemplateResponse("admin.html", {
        "request": request,
        "supabase_url": os.getenv("SUPABASE_URL"),
        "supabase_anon_key": os.getenv("SUPABASE_ANON_KEY")
    })

@app.post("/api/numbers")
async def create_number(data: NumberCreate):
    sb = get_supabase()
    if not sb:
        raise HTTPException(status_code=500, detail="Supabase client not initialized")
    
    try:
        response = sb.table("numbers").insert({"value": data.value}).execute()
        return {"status": "success", "data": response.data}
    except Exception as e:
        # Catch any errors like RLS blocks or network issues
        detail_msg = getattr(e, 'message', str(e))
        if hasattr(e, 'json'):
            err_dict = e.json()
            if isinstance(err_dict, dict) and 'message' in err_dict:
                detail_msg = err_dict['message']
        raise HTTPException(status_code=400, detail=f"Supabase 錯誤: {detail_msg}")

@app.get("/api/numbers")
async def get_numbers():
    sb = get_supabase()
    if not sb:
        raise HTTPException(status_code=500, detail="Supabase client not initialized")
    
    try:
        # Get latest 50 records sorted by created_at desc
        response = sb.table("numbers").select("*").order("created_at", desc=True).limit(50).execute()
        return response.data
    except Exception as e:
        detail_msg = getattr(e, 'message', str(e))
        if hasattr(e, 'json'):
            err_dict = e.json()
            if isinstance(err_dict, dict) and 'message' in err_dict:
                detail_msg = err_dict['message']
        raise HTTPException(status_code=400, detail=f"Supabase 錯誤: {detail_msg}")

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)
