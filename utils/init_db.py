from app import db
from app.models.user import User
from app.models.product import Product, Category
import random
from faker import Faker

fake = Faker()

def init_database():
    """Initialize database with sample data if empty"""
    # Check if database is already populated
    if User.query.count() > 0:
        return
    
    print("Initializing database with sample data...")
    
    # Create admin user
    admin = User(
        username="admin",
        email="admin@example.com",
        password="adminpassword",
        first_name="Admin",
        last_name="User",
        is_admin=True
    )
    
    db.session.add(admin)
    db.session.commit()
    
    # Create categories
    categories = [
        ("Electronics", "Gadgets and electronic devices"),
        ("Clothing", "Fashion items and apparel"),
        ("Home & Kitchen", "Items for your home and kitchen"),
        ("Books", "Books in various genres"),
        ("Sports & Outdoors", "Equipment for sports and outdoor activities")
    ]
    
    category_objects = []
    for name, description in categories:
        category = Category(name=name, description=description)
        db.session.add(category)
        category_objects.append(category)
    
    db.session.commit()
    
    # Create products
    product_data = [
        # Electronics
        {
            "name": "Smartphone X Pro",
            "description": "Latest smartphone with advanced camera and all-day battery life.",
            "price": 799.99,
            "discount_price": 749.99,
            "stock": 25,
            "category_id": 1,
            "is_featured": True
        },
        {
            "name": "Ultra HD Smart TV 55\"",
            "description": "Crystal clear 4K display with smart capabilities and streaming apps built-in.",
            "price": 599.99,
            "discount_price": None,
            "stock": 10,
            "category_id": 1,
            "is_featured": True
        },
        {
            "name": "Wireless Noise-Cancelling Headphones",
            "description": "Premium sound quality with active noise cancellation for immersive listening.",
            "price": 199.99,
            "discount_price": 169.99,
            "stock": 30,
            "category_id": 1,
            "is_featured": False
        },
        {
            "name": "Laptop Pro 15\"",
            "description": "Powerful laptop for professionals with high-performance specs.",
            "price": 1299.99,
            "discount_price": 1199.99,
            "stock": 15,
            "category_id": 1,
            "is_featured": True
        },
        {
            "name": "Smart Watch Series 5",
            "description": "Track your fitness, receive notifications, and more on your wrist.",
            "price": 249.99,
            "discount_price": None,
            "stock": 20,
            "category_id": 1,
            "is_featured": False
        },
        
        # Clothing
        {
            "name": "Men's Classic Fit T-Shirt",
            "description": "Comfortable cotton t-shirt perfect for everyday wear.",
            "price": 24.99,
            "discount_price": 19.99,
            "stock": 50,
            "category_id": 2,
            "is_featured": False
        },
        {
            "name": "Women's Slim Jeans",
            "description": "Stylish slim-fit jeans with stretch for comfort.",
            "price": 49.99,
            "discount_price": None,
            "stock": 40,
            "category_id": 2,
            "is_featured": True
        },
        {
            "name": "Winter Parka Jacket",
            "description": "Warm winter jacket with water-resistant exterior and cozy lining.",
            "price": 129.99,
            "discount_price": 99.99,
            "stock": 25,
            "category_id": 2,
            "is_featured": True
        },
        {
            "name": "Athletic Running Shoes",
            "description": "Lightweight, breathable shoes designed for running and training.",
            "price": 89.99,
            "discount_price": 79.99,
            "stock": 35,
            "category_id": 2,
            "is_featured": False
        },
        {
            "name": "Leather Belt",
            "description": "Genuine leather belt with classic buckle design.",
            "price": 29.99,
            "discount_price": None,
            "stock": 60,
            "category_id": 2,
            "is_featured": False
        },
        
        # Home & Kitchen
        {
            "name": "Stainless Steel Cookware Set",
            "description": "10-piece cookware set for all your cooking needs.",
            "price": 149.99,
            "discount_price": 129.99,
            "stock": 20,
            "category_id": 3,
            "is_featured": True
        },
        {
            "name": "Smart Home Speaker",
            "description": "Voice-controlled speaker for music, information, and smart home control.",
            "price": 99.99,
            "discount_price": None,
            "stock": 30,
            "category_id": 3,
            "is_featured": True
        },
        {
            "name": "Memory Foam Mattress Queen",
            "description": "Comfortable memory foam mattress for better sleep.",
            "price": 499.99,
            "discount_price": 449.99,
            "stock": 10,
            "category_id": 3,
            "is_featured": False
        },
        {
            "name": "Robot Vacuum Cleaner",
            "description": "Automated vacuum for effortless floor cleaning.",
            "price": 299.99,
            "discount_price": 249.99,
            "stock": 15,
            "category_id": 3,
            "is_featured": True
        },
        {
            "name": "Blender & Smoothie Maker",
            "description": "Powerful blender for smoothies, soups, and more.",
            "price": 79.99,
            "discount_price": None,
            "stock": 25,
            "category_id": 3,
            "is_featured": False
        },
        
        # Books
        {
            "name": "The Art of Programming",
            "description": "Comprehensive guide to modern programming practices.",
            "price": 39.99,
            "discount_price": None,
            "stock": 20,
            "category_id": 4,
            "is_featured": False
        },
        {
            "name": "Mystery at Midnight",
            "description": "Thrilling mystery novel that will keep you guessing until the last page.",
            "price": 14.99,
            "discount_price": 12.99,
            "stock": 30,
            "category_id": 4,
            "is_featured": True
        },
        {
            "name": "Cooking Around the World",
            "description": "Explore international cuisines with this beautiful cookbook.",
            "price": 24.99,
            "discount_price": None,
            "stock": 25,
            "category_id": 4,
            "is_featured": False
        },
        {
            "name": "Business Strategy Guide",
            "description": "Learn effective business strategies from industry experts.",
            "price": 29.99,
            "discount_price": 24.99,
            "stock": 15,
            "category_id": 4,
            "is_featured": False
        },
        {
            "name": "Science Fiction Anthology",
            "description": "Collection of the best science fiction short stories of the year.",
            "price": 19.99,
            "discount_price": None,
            "stock": 20,
            "category_id": 4,
            "is_featured": True
        },
        
        # Sports & Outdoors
        {
            "name": "Yoga Mat Premium",
            "description": "Thick, non-slip yoga mat for comfortable practice.",
            "price": 34.99,
            "discount_price": 29.99,
            "stock": 40,
            "category_id": 5,
            "is_featured": True
        },
        {
            "name": "Mountain Bike",
            "description": "Durable mountain bike for trail riding and outdoor adventures.",
            "price": 399.99,
            "discount_price": 349.99,
            "stock": 10,
            "category_id": 5,
            "is_featured": True
        },
        {
            "name": "Tennis Racket Pro",
            "description": "Professional-grade tennis racket for serious players.",
            "price": 129.99,
            "discount_price": None,
            "stock": 15,
            "category_id": 5,
            "is_featured": False
        },
        {
            "name": "Camping Tent 4-Person",
            "description": "Spacious tent for family camping trips, easy to set up.",
            "price": 149.99,
            "discount_price": 129.99,
            "stock": 20,
            "category_id": 5,
            "is_featured": False
        },
        {
            "name": "Fitness Tracker",
            "description": "Monitor your workouts, heart rate, and activities throughout the day.",
            "price": 79.99,
            "discount_price": 69.99,
            "stock": 30,
            "category_id": 5,
            "is_featured": True
        }
    ]
    
    # Add 25 more random products
    for _ in range(25):
        category_id = random.randint(1, 5)
        price = round(random.uniform(9.99, 999.99), 2)
        discount = None
        if random.choice([True, False]):
            discount = round(price * 0.9, 2)  # 10% discount
        
        product_data.append({
            "name": fake.catch_phrase(),
            "description": fake.paragraph(nb_sentences=4),
            "price": price,
            "discount_price": discount,
            "stock": random.randint(5, 100),
            "category_id": category_id,
            "is_featured": random.choice([True, False])
        })
    
    # Create the products
    for data in product_data:
        product = Product(**data)
        db.session.add(product)
    
    db.session.commit()
    print("Database initialized with sample data!")
