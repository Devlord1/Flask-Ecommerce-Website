from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename
import os
import uuid
from app import db
from app.models.user import User
from app.models.product import Product, Category
from app.models.order import Order
from app.forms.admin import ProductForm, CategoryForm

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# Admin access decorator
def admin_required(f):
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return login_required(decorated_function)

@admin_bp.route('/')
@admin_required
def admin_dashboard():
    total_products = Product.query.count()
    total_users = User.query.count()
    total_orders = Order.query.count()
    recent_orders = Order.query.order_by(Order.order_date.desc()).limit(5).all()
    low_stock_products = Product.query.filter(Product.stock < 10).limit(5).all()
    
    return render_template('admin/dashboard.html', 
                          title='Admin Dashboard',
                          total_products=total_products,
                          total_users=total_users,
                          total_orders=total_orders,
                          recent_orders=recent_orders,
                          low_stock_products=low_stock_products)

# Products Management
@admin_bp.route('/products')
@admin_required
def products():
    page = request.args.get('page', 1, type=int)
    products = Product.query.paginate(page=page, per_page=10)
    
    return render_template('admin/products/products.html', title='Manage Products', products=products)

@admin_bp.route('/products/add', methods=['GET', 'POST'])
@admin_required
def add_product():
    form = ProductForm()
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
    
    if form.validate_on_submit():
        filename = 'default_product.jpg'
        
        if form.image.data:
            file = form.image.data
            filename = secure_filename(f"{uuid.uuid4()}_{file.filename}")
            file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
        
        product = Product(
            name=form.name.data,
            description=form.description.data,
            price=form.price.data,
            discount_price=form.discount_price.data if form.discount_price.data else None,
            stock=form.stock.data,
            category_id=form.category_id.data,
            is_featured=form.is_featured.data,
            image_file=filename
        )
        
        db.session.add(product)
        db.session.commit()
        
        flash('Product added successfully!', 'success')
        return redirect(url_for('admin.products'))
    
    return render_template('admin/products/product_form.html', title='Add Product', form=form, action='Add')

@admin_bp.route('/products/edit/', methods=['GET', 'POST'])
@admin_required
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    form = ProductForm()
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
    
    if form.validate_on_submit():
        product.name = form.name.data
        product.description = form.description.data
        product.price = form.price.data
        product.discount_price = form.discount_price.data if form.discount_price.data else None
        product.stock = form.stock.data
        product.category_id = form.category_id.data
        product.is_featured = form.is_featured.data
        
        if form.image.data:
            # Remove old image if not default
            if product.image_file != 'default_product.jpg':
                try:
                    os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], product.image_file))
                except:
                    pass
            
            # Save new image
            file = form.image.data
            filename = secure_filename(f"{uuid.uuid4()}_{file.filename}")
            file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
            product.image_file = filename
        
        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('admin.products'))
    
    elif request.method == 'GET':
        form.name.data = product.name
        form.description.data = product.description
        form.price.data = product.price
        form.discount_price.data = product.discount_price
        form.stock.data = product.stock
        form.category_id.data = product.category_id
        form.is_featured.data = product.is_featured
    
    return render_template('admin/products/product_form.html', 
                          title='Edit Product',
                          form=form,
                          action='Edit',
                          product=product)

@admin_bp.route('/products/delete/', methods=['POST'])
@admin_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    
    # Remove product image if not default
    if product.image_file != 'default_product.jpg':
        try:
            os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], product.image_file))
        except:
            pass
    
    db.session.delete(product)
    db.session.commit()
    
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('admin.products'))

# Categories Management
@admin_bp.route('/categories')
@admin_required
def categories():
    categories = Category.query.all()
    return render_template('admin/categories/categories.html', title='Manage Categories', categories=categories)

@admin_bp.route('/categories/add', methods=['GET', 'POST'])
@admin_required
def add_category():
    form = CategoryForm()
    
    if form.validate_on_submit():
        category = Category(
            name=form.name.data,
            description=form.description.data
        )
        
        db.session.add(category)
        db.session.commit()
        
        flash('Category added successfully!', 'success')
        return redirect(url_for('admin.categories'))
    
    return render_template('admin/categories/category_form.html', title='Add Category', form=form, action='Add')

@admin_bp.route('/categories/edit/', methods=['GET', 'POST'])
@admin_required
def edit_category(category_id):
    category = Category.query.get_or_404(category_id)
    form = CategoryForm()
    
    if form.validate_on_submit():
        category.name = form.name.data
        category.description = form.description.data
        
        db.session.commit()
        flash('Category updated successfully!', 'success')
        return redirect(url_for('admin.categories'))
    
    elif request.method == 'GET':
        form.name.data = category.name
        form.description.data = category.description
    
    return render_template('admin/categories/category_form.html', 
                          title='Edit Category',
                          form=form,
                          action='Edit')

@admin_bp.route('/categories/delete/', methods=['POST'])
@admin_required
def delete_category(category_id):
    category = Category.query.get_or_404(category_id)
    
    # Check if category has products
    if category.products:
        flash('Cannot delete category that has products. Remove or reassign products first.', 'danger')
        return redirect(url_for('admin.categories'))
    
    db.session.delete(category)
    db.session.commit()
    
    flash('Category deleted successfully!', 'success')
    return redirect(url_for('admin.categories'))

# Orders Management
@admin_bp.route('/orders')
@admin_required
def orders():
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    
    query = Order.query
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    orders = query.order_by(Order.order_date.desc()).paginate(page=page, per_page=10)
    
    return render_template('admin/orders/orders.html', 
                          title='Manage Orders',
                          orders=orders,
                          status_filter=status_filter)

@admin_bp.route('/orders/')
@admin_required
def order_detail(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('admin/orders/order_detail.html', title=f'Order #{order.id}', order=order)

@admin_bp.route('/orders/update-status/', methods=['POST'])
@admin_required
def update_order_status(order_id):
    order = Order.query.get_or_404(order_id)
    status = request.form.get('status')
    
    if status in ['pending', 'shipped', 'delivered', 'cancelled']:
        order.status = status
        db.session.commit()
        flash(f'Order status updated to {status}!', 'success')
    
    return redirect(url_for('admin.order_detail', order_id=order.id))

# Users Management
@admin_bp.route('/users')
@admin_required
def users():
    page = request.args.get('page', 1, type=int)
    users = User.query.paginate(page=page, per_page=10)
    
    return render_template('admin/users/users.html', title='Manage Users', users=users)

@admin_bp.route('/users/toggle-admin/', methods=['POST'])
@admin_required
def toggle_admin(user_id):
    if current_user.id == user_id:
        flash('You cannot change your own admin status!', 'danger')
        return redirect(url_for('admin.users'))
    
    user = User.query.get_or_404(user_id)
    user.is_admin = not user.is_admin
    db.session.commit()
    
    action = 'granted' if user.is_admin else 'revoked'
    flash(f'Admin privileges {action} for {user.username}!', 'success')
    
    return redirect(url_for('admin.users'))
