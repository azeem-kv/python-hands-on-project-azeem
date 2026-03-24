"""Seed script to populate the database with initial products."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database.database import SessionLocal, engine, Base
from app.models.product import Product

PRODUCTS = [
    {
        "name": "Wireless Bluetooth Headphones",
        "description": "Premium noise-cancelling headphones with 30-hour battery life",
        "price": 149.99,
        "stock": 50,
        "category": "Electronics"
    },
    {
        "name": "USB-C Hub 7-in-1",
        "description": "Multi-port adapter with HDMI, USB 3.0, SD card reader",
        "price": 49.99,
        "stock": 100,
        "category": "Electronics"
    },
    {
        "name": "Mechanical Keyboard RGB",
        "description": "Gaming keyboard with Cherry MX switches and RGB lighting",
        "price": 129.99,
        "stock": 30,
        "category": "Electronics"
    },
    {
        "name": "Ergonomic Office Chair",
        "description": "Adjustable lumbar support, mesh back, armrests included",
        "price": 299.99,
        "stock": 20,
        "category": "Furniture"
    },
    {
        "name": "Standing Desk Converter",
        "description": "Height adjustable desk riser for healthy working",
        "price": 199.99,
        "stock": 15,
        "category": "Furniture"
    },
    {
        "name": "LED Desk Lamp",
        "description": "Dimmable lamp with USB charging port and touch control",
        "price": 39.99,
        "stock": 75,
        "category": "Lighting"
    },
    {
        "name": "Wireless Mouse",
        "description": "Ergonomic design with silent clicks and long battery life",
        "price": 29.99,
        "stock": 120,
        "category": "Electronics"
    },
    {
        "name": "Laptop Stand Aluminum",
        "description": "Adjustable height laptop riser for better posture",
        "price": 45.99,
        "stock": 60,
        "category": "Accessories"
    },
    {
        "name": "Webcam 4K Ultra HD",
        "description": "Professional webcam with auto-focus and noise reduction mic",
        "price": 89.99,
        "stock": 40,
        "category": "Electronics"
    },
    {
        "name": "Monitor 27-inch 4K",
        "description": "IPS panel with USB-C connectivity and HDR support",
        "price": 449.99,
        "stock": 25,
        "category": "Electronics"
    },
    {
        "name": "Notebook Journal Premium",
        "description": "Leather-bound A5 journal with 200 pages of premium paper",
        "price": 24.99,
        "stock": 200,
        "category": "Stationery"
    },
    {
        "name": "Desk Organizer Set",
        "description": "Bamboo organizer with pen holder and document tray",
        "price": 34.99,
        "stock": 80,
        "category": "Accessories"
    },
    {
        "name": "Coffee Mug Thermal",
        "description": "Insulated stainless steel mug keeps drinks hot for 6 hours",
        "price": 19.99,
        "stock": 150,
        "category": "Kitchen"
    },
    {
        "name": "Portable Charger 20000mAh",
        "description": "Fast charging power bank with dual USB ports",
        "price": 39.99,
        "stock": 90,
        "category": "Electronics"
    },
    {
        "name": "Wireless Charging Pad",
        "description": "Qi-compatible fast wireless charger for all devices",
        "price": 24.99,
        "stock": 110,
        "category": "Electronics"
    },
    {
        "name": "Cable Management Kit",
        "description": "Complete kit with clips, ties, and sleeves for tidy cables",
        "price": 14.99,
        "stock": 200,
        "category": "Accessories"
    },
    {
        "name": "Desk Mat XXL",
        "description": "Extended mouse pad covering full desk surface",
        "price": 29.99,
        "stock": 70,
        "category": "Accessories"
    },
    {
        "name": "Blue Light Glasses",
        "description": "Computer glasses reducing eye strain from screen time",
        "price": 34.99,
        "stock": 85,
        "category": "Health"
    },
    {
        "name": "Air Purifier Compact",
        "description": "HEPA filter air purifier for small to medium rooms",
        "price": 79.99,
        "stock": 35,
        "category": "Home"
    },
    {
        "name": "Smart Water Bottle",
        "description": "Temperature display and hydration reminder LED",
        "price": 29.99,
        "stock": 95,
        "category": "Health"
    },
]


def seed_products():
    """Seed the database with initial products."""
    db = SessionLocal()
    try:
        existing_count = db.query(Product).count()
        if existing_count > 0:
            print(f"Database already has {existing_count} products. Skipping seed.")
            return
        
        for product_data in PRODUCTS:
            product = Product(**product_data)
            db.add(product)
        
        db.commit()
        print(f"Successfully seeded {len(PRODUCTS)} products!")
        
    except Exception as e:
        db.rollback()
        print(f"Error seeding products: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    print("Creating tables if they don't exist...")
    from app.models import User, Product, Order, OrderItem
    Base.metadata.create_all(bind=engine)
    
    print("Seeding products...")
    seed_products()
