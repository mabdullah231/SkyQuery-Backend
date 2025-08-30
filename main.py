from fastapi import FastAPI
from routes.chat_routes import router as chat_router
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"], 
    allow_credentials=True,
    allow_methods=["*"],  
    allow_headers=["*"],  
)

app.include_router(chat_router)

@app.get("/")
async def read_root():
    return {"message": "Welcome to SkyQuery Chatbot!"}
