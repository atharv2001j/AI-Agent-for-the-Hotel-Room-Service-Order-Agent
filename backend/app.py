
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, List, Dict
import uvicorn
from agent import agent
from database import db

app = FastAPI(title="Hotel Room Service Agent")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request models
class ChatRequest(BaseModel):
    guest_id: str
    message: str
    context: Optional[Dict] = None

class OrderHistoryRequest(BaseModel):
    guest_id: str

class ResetRequest(BaseModel):
    guest_id: str

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    db.initialize_menu()
    print("Database initialized")

# API endpoints
@app.get("/")
async def root():
    return FileResponse("../frontend/index.html")

# Process chat message
@app.post("/api/chat")
async def chat(request: ChatRequest):
    try:
        response = agent.process_message(
            guest_id=request.guest_id,
            message=request.message,
            context=request.context
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/menu")
async def get_menu():
    try:
        items = db.get_available_items()
        return {"success": True, "menu": items}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/orders/history")
async def get_order_history(request: OrderHistoryRequest):
    try:
        orders = db.get_guest_orders(request.guest_id)
        return {"success": True, "orders": orders}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/conversation/reset")
async def reset_conversation(request: ResetRequest):
    try:
        agent.reset_conversation(request.guest_id)
        return {"success": True, "message": "Conversation reset successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "room-service-agent"}

app.mount("/static", StaticFiles(directory="../frontend"), name="static")

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
