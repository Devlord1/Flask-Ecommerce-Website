from datetime import datetime
from app import db

class Cart(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    created_date = db.Column(db.DateTime, default=datetime.utcnow)
    updated_date = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    items = db.relationship('CartItem', backref='cart', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f''
    
    @property
    def total_items(self):
        return sum(item.quantity for item in self.items)
    
    @property
    def total_amount(self):
        return sum(item.subtotal for item in self.items)
    
    def add_product(self, product_id, quantity=1):
        item = CartItem.query.filter_by(cart_id=self.id, product_id=product_id).first()
        
        if item:
            item.quantity += quantity
        else:
            item = CartItem(cart_id=self.id, product_id=product_id, quantity=quantity)
            db.session.add(item)
        
        self.updated_date = datetime.utcnow()
        db.session.commit()
        
    def update_item(self, product_id, quantity):
        item = CartItem.query.filter_by(cart_id=self.id, product_id=product_id).first()
        
        if item:
            if quantity <= 0:
                db.session.delete(item)
            else:
                item.quantity = quantity
                
            self.updated_date = datetime.utcnow()
            db.session.commit()
    
    def remove_item(self, product_id):
        item = CartItem.query.filter_by(cart_id=self.id, product_id=product_id).first()
        
        if item:
            db.session.delete(item)
            self.updated_date = datetime.utcnow()
            db.session.commit()
    
    def clear(self):
        for item in self.items:
            db.session.delete(item)
        
        self.updated_date = datetime.utcnow()
        db.session.commit()

class CartItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cart_id = db.Column(db.Integer, db.ForeignKey('cart.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1, nullable=False)
    date_added = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f''
    
    @property
    def subtotal(self):
        from app.models.product import Product
        product = Product.query.get(self.product_id)
        price = product.discount_price if product.discount_price else product.price
        return price * self.quantity
