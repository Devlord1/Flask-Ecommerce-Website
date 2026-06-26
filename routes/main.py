from flask import Blueprint, render_template, redirect, url_for
from app.models.product import Product, Category

main_bp = Blueprint('main', __name__)




@main_bp.route('/search')
def search():
    query = request.args.get('query')

    # Dummy data (replace with DB query later)
    dummy_products = [
        {"name": "Watch"},
        {"name": "Shoes"},
        {"name": "Backpack"},
    ]
    results = [p for p in dummy_products if query.lower() in p["name"].lower()]
    
    return render_template('search_results.html', query=query, products=results)

@main_bp.route('/')
def index():
    featured_products = Product.query.filter_by(is_featured=True).limit(8).all()
    categories = Category.query.all()
    return render_template('home.html', 
                          featured_products=featured_products,
                          categories=categories,
                          title='Welcome to ShopEase')

@main_bp.route('/about')
def about():
    return render_template('about.html', title='About Us')

@main_bp.route('/contact')
def contact():
    return render_template('contact.html', title='Contact Us')
