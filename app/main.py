import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError

from app.database import connect_db, close_db
from app.routes import employees, attendance, dashboard

load_dotenv()

ALLOWED_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    yield
    await close_db()


app = FastAPI(title="HRMS Lite API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS if "*" not in ALLOWED_ORIGINS else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(employees.router)
app.include_router(attendance.router)
app.include_router(dashboard.router)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    errors = exc.errors()
    if errors:
        first = errors[0]
        loc = ".".join(str(x) for x in first["loc"] if x != "body")
        msg = first.get("msg", "Validation error")
        if loc:
            msg = f"{loc}: {msg}"
    else:
        msg = "Validation error"
    from fastapi.responses import JSONResponse
    return JSONResponse(
        status_code=400,
        content={"detail": msg},
    )


@app.get("/")
async def root():
    return {"message": "HRMS Lite API", "docs": "/docs"}
