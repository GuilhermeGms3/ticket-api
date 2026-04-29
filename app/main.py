from fastapi import FastAPI

from app.database import Base, engine
from app.routers import auth, tickets

Base.metadata.create_all(bind=engine)

app = FastAPI(title="ticket-api", version="0.1.0")


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(tickets.router)
