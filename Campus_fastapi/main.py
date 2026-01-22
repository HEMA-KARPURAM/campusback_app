from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
from auth import router as auth_router

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # ✅ allow all (for development)
    allow_credentials=True,
    allow_methods=["*"],          # ✅ allow all methods
    allow_headers=["*"],          # ✅ allow all headers
)

app.include_router(auth_router)

@app.get("/")
def root():
    return {"message": "Backend running"}
