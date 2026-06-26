from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify
from flask_login import current_user, login_required
from app import db
from app.models.cart import Cart, CartItem
from app.models.product import Product
from app.models.order import Order, OrderItem
from app.forms.checkout import CheckoutForm

cart_bp = Blueprint('cart', __name__, url_prefix='/cart')

@cart_bp.route('/')
@login_required
def view_cart():
    cart = Cart.query.filter_by(user_id=current_user.id).first()
    
    if not cart:
        cart = Cart(user_id=current_user.id)
        db.session.add(cart)
        db.session.commit()
        
    return render_template('cart/cart.html', title='Your Cart', cart=cart)

@cart_bp.route('/buy-now/<int:product_id>')
@login_required
def buy_now(product_id):
    product = Product.query.get_or_404(product_id)
    
    # Create a temporary cart with only this product
    cart = Cart.query.filter_by(user_id=current_user.id).first()
    if not cart:
        cart = Cart(user_id=current_user.id)
        db.session.add(cart)
        db.session.commit()

    cart.clear()  # clear cart if you want buy-now to be instant
    cart.add_product(product_id, 1)

    return redirect(url_for('cart.checkout'))

@cart_bp.route('/add/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    product = Product.query.get_or_404(product_id)
    quantity = int(request.form.get('quantity', 1))
    
    cart = Cart.query.filter_by(user_id=current_user.id).first()
    
    if not cart:
        cart = Cart(user_id=current_user.id)
        db.session.add(cart)
        db.session.commit()
    
    cart.add_product(product_id, quantity)
    flash(f'{product.name} added to your cart!', 'success')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({
            'success': True,
            'cart_total': cart.total_items,
            'message': f'{product.name} added to your cart!'
        })
    
    return redirect(url_for('products.product_detail', product_id=product_id))

@cart_bp.route('/update/', methods=['POST'])
@login_required
def update_cart(product_id):
    cart = Cart.query.filter_by(user_id=current_user.id).first()
    quantity = int(request.form.get('quantity', 0))
    
    if cart:
        cart.update_item(product_id, quantity)
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({
            'success': True,
            'cart_total': cart.total_items,
            'cart_amount': cart.total_amount
        })
    
    return redirect(url_for('cart.view_cart'))

@cart_bp.route('/remove/', methods=['POST'])
@login_required
def remove_from_cart(product_id):
    cart = Cart.query.filter_by(user_id=current_user.id).first()
    
    if cart:
        cart.remove_item(product_id)
        flash('Item removed from cart!', 'success')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({
            'success': True,
            'cart_total': cart.total_items,
            'cart_amount': cart.total_amount
        })
    
    return redirect(url_for('cart.view_cart'))

@cart_bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart = Cart.query.filter_by(user_id=current_user.id).first()
    
    if not cart or not cart.items:
        flash('Your cart is empty!', 'info')
        return redirect(url_for('products.all_products'))
    
    form = CheckoutForm()
    
    if form.validate_on_submit():
        # Create order
        order = Order(
            user_id=current_user.id,
            shipping_address=f"{form.address.data}, {form.city.data}, {form.state.data}, {form.zip_code.data}, {form.country.data}",
            payment_method=form.payment_method.data,
            total_amount=cart.total_amount
        )
        
        db.session.add(order)
        db.session.flush()  # Get order ID without committing
        
        # Create order items
        for cart_item in cart.items:
            product = Product.query.get(cart_item.product_id)
            price = product.discount_price if product.discount_price else product.price
            
            order_item = OrderItem(
                order_id=order.id,
                product_id=cart_item.product_id,
                quantity=cart_item.quantity,
                price=price
            )
            
            db.session.add(order_item)
            
            # Update product stock
            product.stock -= cart_item.quantity
            
        # Clear cart
        cart.clear()
        
        db.session.commit()
        
        flash('Your order has been placed successfully!', 'success')
        return redirect(url_for('cart.order_confirmation', order_id=order.id))
    
    return render_template('cart/checkout.html', title='Checkout', form=form, cart=cart)

@cart_bp.route('/order-confirmation/')
@login_required
def order_confirmation(order_id):
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    
    return render_template('cart/order_confirmation.html', title='Order Confirmation', order=order)

@cart_bp.route('/orders')
@login_required
def orders():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.order_date.desc()).all()
    
    return render_template('cart/orders.html', title='Your Orders', orders=orders)

@cart_bp.route('/order/')
@login_required
def order_detail(order_id):
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    
    return render_template('cart/order_detail.html', title=f'Order #{order.id}', order=order)
