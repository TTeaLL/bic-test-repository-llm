from fastapi import FastAPI
from dotenv import load_dotenv
from app.router import router
import os

base_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(base_dir, '..', '.env')
load_dotenv(env_path)
load_dotenv()

app = FastAPI()
app.include_router(router)

@app.get("/")
async def root():
    return {"message": "OpenRouter API Gateway"}