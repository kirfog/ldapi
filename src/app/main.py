import asyncio
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI

from src.app.routes import ou_routes, users_routes


async def background_task_function():
    print(f"Background task started at: {datetime.now().strftime('%H:%M:%S')}")
    while True:
        print(f"[Working...] {datetime.now().strftime('%H:%M:%S')}")
        await asyncio.sleep(60)


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Application starting up, starting background task...")
    task = asyncio.create_task(background_task_function())
    yield
    print("Application shutting down, cancelling background task...")
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        print("Background task cancelled successfully.")


app = FastAPI(lifespan=lifespan)


app.include_router(users_routes.router, prefix="/user", tags=["user"])
app.include_router(ou_routes.router, prefix="/ou", tags=["ou"])
