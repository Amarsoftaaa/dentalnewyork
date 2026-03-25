from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.database import Base, engine, SessionLocal
from app.routers import services, dentists, availability, bookings

# Create tables on startup (safe no-op if they already exist)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SmilePro Dental Clinic",
    description="Dental clinic booking system API",
    version="1.0.0",
)


@app.on_event("startup")
async def auto_seed():
    """Populate demo data automatically when the database is empty."""
    from app.models import Service
    db = SessionLocal()
    try:
        if db.query(Service).count() == 0:
            import seed as seed_module
            seed_module.seed()
    finally:
        db.close()

# Static files & templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# API routers
app.include_router(services.router)
app.include_router(dentists.router)
app.include_router(availability.router)
app.include_router(bookings.router)


# ── Page routes ────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/services", response_class=HTMLResponse)
async def services_page(request: Request):
    return templates.TemplateResponse("services.html", {"request": request})


@app.get("/book", response_class=HTMLResponse)
async def book_page(request: Request):
    return templates.TemplateResponse("book.html", {"request": request})


@app.get("/book/confirm/{token}", response_class=HTMLResponse)
async def confirm_page(request: Request, token: str):
    return templates.TemplateResponse("confirm.html", {"request": request, "token": token})


@app.get("/book/cancel/{token}", response_class=HTMLResponse)
async def cancel_page(request: Request, token: str):
    return templates.TemplateResponse("cancel.html", {"request": request, "token": token})
