from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import audit, auth_users, classes, dashboard, roles, schools, terms, verification
from .seed import ensure_seeded


@asynccontextmanager
async def lifespan(_: FastAPI):
    ensure_seeded()
    yield

app = FastAPI(
    title="Almaa District Governance API",
    version="1.0.0",
    description="District-scoped governance APIs for the Almaa EDU take-home prototype.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


for router in [
    auth_users.router,
    dashboard.router,
    schools.router,
    terms.router,
    roles.router,
    classes.router,
    audit.router,
    verification.router,
]:
    app.include_router(router)
