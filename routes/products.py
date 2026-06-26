from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify
from flask_login import current_user
from app import db
from app.models.product import Product, Category

products_bp = Blueprint('products', __name__, url_prefix='/products')

@products_bp.route('/')
def all_products():
    page = request.args.get('page', 1, type=int)
    category_id = request.args.get('category', type=int)
    search_query = request.args.get('search', '')

    products_query = Product.query

    if category_id:
        products_query = products_query.filter_by(category_id=category_id)

    if search_query:
        products_query = products_query.filter(Product.name.contains(search_query) | 
                                              Product.description.contains(search_query))

    products = products_query.paginate(page=page, per_page=12)
    categories = Category.query.all()

    return render_template('products/product_list.html', 
                          title='Products',
                          products=products,
                          categories=categories,
                          current_category=category_id,
                          search_query=search_query)

@products_bp.route('/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    related_products = Product.query.filter_by(category_id=product.category_id).filter(Product.id != product_id).limit(4).all()

    return render_template('products/product_detail.html',
                          title=product.name,
                          product=product,
                          related_products=related_products)

@products_bp.route('/category/<int:category_id>')
def category_products(category_id):
    category = Category.query.get_or_404(category_id)
    page = request.args.get('page', 1, type=int)

    products = Product.query.filter_by(category_id=category_id).paginate(page=page, per_page=12)
    categories = Category.query.all()

    return render_template('products/product_list.html',
                          title=f'{category.name} Products',
                          products=products,
                          categories=categories,
                          current_category=category_id)

@products_bp.route('/api/products')
def api_products():
    """API endpoint for AJAX requests"""
    category_id = request.args.get('category', type=int)
    search_query = request.args.get('search', '')

    products_query = Product.query

    if category_id:
        products_query = products_query.filter_by(category_id=category_id)

    if search_query:
        products_query = products_query.filter(Product.name.contains(search_query) | 
                                              Product.description.contains(search_query))

    products = products_query.limit(20).all()

    return jsonify([product.to_dict() for product in products])
