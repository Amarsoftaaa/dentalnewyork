"""
Seed the database with demo data.
Run manually:  python seed.py
Also called automatically by main.py on first startup.
"""
from sqlalchemy import text

from app.database import SessionLocal, Base, engine
from app.models import Booking, Dentist, Service


services_data = [
    # Preventive
    {"name": "Dental Cleaning", "category": "Preventive", "duration_minutes": 60, "price": "120.00",
     "icon_name": "sparkles",
     "description": "Professional cleaning to remove plaque, tartar, and surface stains, keeping your gums healthy and your smile bright."},
    {"name": "Dental Exam & X-Rays", "category": "Preventive", "duration_minutes": 60, "price": "150.00",
     "icon_name": "magnifying-glass",
     "description": "Comprehensive oral examination with digital X-rays to catch problems early before they become costly."},
    {"name": "Fluoride Treatment", "category": "Preventive", "duration_minutes": 30, "price": "45.00",
     "icon_name": "shield-check",
     "description": "Protective fluoride application to strengthen enamel and prevent cavities, ideal for children and adults."},

    # Cosmetic
    {"name": "Teeth Whitening", "category": "Cosmetic", "duration_minutes": 90, "price": "350.00",
     "icon_name": "sun",
     "description": "In-office professional whitening treatment that brightens your smile up to 8 shades in one visit."},
    {"name": "Dental Veneers", "category": "Cosmetic", "duration_minutes": 120, "price": "900.00",
     "icon_name": "star",
     "description": "Ultra-thin porcelain shells custom-crafted to correct chips, gaps, stains, or misshapen teeth."},
    {"name": "Composite Bonding", "category": "Cosmetic", "duration_minutes": 60, "price": "250.00",
     "icon_name": "paint-brush",
     "description": "Tooth-colored resin applied and sculpted to repair chips, cracks, and minor imperfections."},

    # Restorative
    {"name": "Dental Fillings", "category": "Restorative", "duration_minutes": 60, "price": "180.00",
     "icon_name": "wrench-screwdriver",
     "description": "Tooth-colored composite fillings that blend seamlessly to restore decayed or damaged teeth."},
    {"name": "Dental Crowns", "category": "Restorative", "duration_minutes": 90, "price": "1100.00",
     "icon_name": "trophy",
     "description": "Custom porcelain crowns that cap and protect severely damaged or weakened teeth."},
    {"name": "Dental Implants", "category": "Restorative", "duration_minutes": 120, "price": "2500.00",
     "icon_name": "bolt",
     "description": "Permanent titanium implants that replace missing teeth with a natural look and feel."},

    # Orthodontics
    {"name": "Invisalign Consultation", "category": "Orthodontics", "duration_minutes": 60, "price": "0.00",
     "icon_name": "cursor-arrow-ripple",
     "description": "Free consultation to assess if Invisalign clear aligners are the right fit for your smile goals."},
    {"name": "Braces Check-up", "category": "Orthodontics", "duration_minutes": 30, "price": "80.00",
     "icon_name": "adjustments-horizontal",
     "description": "Routine orthodontic check-up and adjustment for patients currently in braces treatment."},

    # Emergency
    {"name": "Emergency Dental Care", "category": "Emergency", "duration_minutes": 60, "price": "200.00",
     "icon_name": "exclamation-circle",
     "description": "Same-day emergency care for severe toothache, broken teeth, lost fillings, or dental trauma."},
]

dentists_data = [
    {
        "full_name": "Dr. Sarah Mitchell",
        "title": "DDS — General & Cosmetic Dentistry",
        "bio": "Dr. Mitchell has over 15 years of experience in general and cosmetic dentistry. She is passionate about creating beautiful, healthy smiles using the latest minimally invasive techniques.",
        "photo_url": "/static/img/dr-sarah.jpg",
    },
    {
        "full_name": "Dr. James Carter",
        "title": "DMD — Restorative & Implant Specialist",
        "bio": "Specializing in complex restorative cases, Dr. Carter brings 12 years of expertise in dental implants, crowns, and full-mouth reconstruction. He is known for his meticulous attention to detail.",
        "photo_url": "/static/img/dr-james.jpg",
    },
    {
        "full_name": "Dr. Priya Sharma",
        "title": "BDS, MSc — Orthodontist",
        "bio": "Dr. Sharma completed her Masters in Orthodontics at NYU and has helped over 3,000 patients achieve straight, confident smiles. She is a certified Invisalign provider.",
        "photo_url": "/static/img/dr-priya.jpg",
    },
]


def seed():
    """Create all tables then populate with demo data. Safe to call multiple times."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # ── Clear in FK-safe order ─────────────────────────────────────────────
        # dentist_services is a bare association table — must be cleared with raw SQL
        db.execute(text("DELETE FROM dentist_services"))
        db.query(Booking).delete()
        db.query(Service).delete()
        db.query(Dentist).delete()
        db.commit()

        # ── Insert services ────────────────────────────────────────────────────
        services = []
        for s in services_data:
            svc = Service(**s)
            db.add(svc)
            services.append(svc)
        db.flush()  # populate IDs before assigning relationships

        # ── Insert dentists ────────────────────────────────────────────────────
        dentists = []
        for d in dentists_data:
            dnt = Dentist(**d)
            db.add(dnt)
            dentists.append(dnt)
        db.flush()

        # ── Assign services to dentists ────────────────────────────────────────
        sarah, james, priya = dentists

        for svc in services:
            if svc.category in ("Preventive", "Cosmetic", "Emergency"):
                sarah.services.append(svc)

        for svc in services:
            if svc.category in ("Restorative", "Preventive", "Emergency"):
                james.services.append(svc)

        for svc in services:
            if svc.category in ("Orthodontics", "Preventive"):
                priya.services.append(svc)

        db.commit()
        print(f"[seed] Done — {len(services)} services, {len(dentists)} dentists.")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
