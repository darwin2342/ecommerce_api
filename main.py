from __future__ import annotations
from dotenv import load_dotenv
import os
load_dotenv()  # Load environment variables from .env file


from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)
from sqlalchemy import ForeignKey, String, DateTime, select
from marshmallow import ValidationError
from typing import List
from datetime import datetime

# Initialize Flask app
app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(app, model_class=Base)
ma=Marshmallow(app)

order_product_association = db.Table(
    "order_products",
    db.Column(
        "order_id",
        db.Integer,
        db.ForeignKey("orders.id"),
        primary_key=True
    ),
    db.Column(
        "product_id",
        db.Integer,
        db.ForeignKey("products.id"),
        primary_key=True
    )
)



class User(db.Model):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    address: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    orders: Mapped[List[Order]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )

    

class Order(db.Model):
    __tablename__ = 'orders'

    id: Mapped[int] = mapped_column(primary_key=True)
    order_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), nullable=False)

    user: Mapped["User"] = relationship(
        back_populates="orders"
    )

    products: Mapped[List["Product"]] = relationship(
        secondary=order_product_association,
        back_populates="orders"
    )

class Product(db.Model):
    __tablename__ = 'products'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    price: Mapped[float] = mapped_column(nullable=False)
    
    orders: Mapped[List["Order"]] = relationship(
        secondary=order_product_association,
        back_populates="products"
    )

class UserSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = User
        load_instance = True

class OrderSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Order
        load_instance = True
        include_fk = True

class ProductSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Product     
        load_instance = True

user_schema = UserSchema()
users_schema = UserSchema(many=True) 

product_schema = ProductSchema()
products_schema = ProductSchema(many=True)

order_schema = OrderSchema()
orders_schema = OrderSchema(many=True)


@app.route('/users', methods=['GET'])
def get_users():
    query = select(User)
    users = db.session.execute(query).scalars().all()

    return users_schema.jsonify(users), 200

@app.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = db.session.get(User, user_id)

    if not user:
        return jsonify({"message": "User not found"}), 404
    
    return user_schema.jsonify(user), 200

@app.route('/users', methods=['POST'])
def create_user():
    try:
        new_user = user_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    db.session.add(new_user)
    db.session.commit()

    return user_schema.jsonify(new_user), 201

@app.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    user = db.session.get(User, user_id)

    if not user:
        return jsonify({"message": "User not found"}), 404

    try:
        updated_user = user_schema.load(
            request.json,
            instance=user,
            partial=True
        )
    except ValidationError as e:
        return jsonify(e.messages), 400


    db.session.commit()
    return user_schema.jsonify(updated_user), 200

@app.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"message": "User not found"}), 404

    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "User deleted successfully"}), 200

@app.route('/products', methods=['GET'])
def get_products():
    query = select(Product)
    products = db.session.execute(query).scalars().all()

    return products_schema.jsonify(products), 200

@app.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    product = db.session.get(Product, product_id)
    if not product:
        return jsonify({"message": "Product not found"}), 404
    return product_schema.jsonify(product), 200

@app.route('/products', methods=['POST'])
def create_product():
    try:
        new_product = product_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    db.session.add(new_product)
    db.session.commit()

    return product_schema.jsonify(new_product), 201

@app.route('/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    product = db.session.get(Product, product_id)

    if not product:
        return jsonify({"message": "Product not found"}), 404

    try:
        updated_product = product_schema.load(
            request.json, 
            instance=product, 
            partial=True)
    except ValidationError as e:
        return jsonify(e.messages), 400


    db.session.commit()
    return product_schema.jsonify(updated_product), 200

@app.route('/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    product = db.session.get(Product, product_id)
    if not product:
        return jsonify({"message": "Product not found"}), 404

    db.session.delete(product)
    db.session.commit()
    return jsonify({"message": "Product deleted successfully"}), 200

@app.route('/orders', methods=['POST'])
def create_order():
    try:
        new_order = order_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    user = db.session.get(User, new_order.user_id)

    if not user:
        return jsonify({"message": "User not found"}), 404
    
    db.session.add(new_order)
    db.session.commit()

    return order_schema.jsonify(new_order), 201

@app.route('/orders/<int:order_id>/add_product/<int:product_id>', methods=['PUT'])
def add_product_to_order(order_id, product_id):
    order = db.session.get(Order, order_id)
    
    if not order:
        return jsonify({"message": "Order not found"}), 404
    
    product = db.session.get(Product, product_id)

    if not product:
        return jsonify({"message": "Product not found"}), 404
    
    if product in order.products:
        return jsonify({"message": "Product already added to order"}), 400

    order.products.append(product)
    db.session.commit()

    return jsonify({"message": "Product added to order successfully"}), 200

@app.route('/orders/<int:order_id>/remove_product/<int:product_id>', methods=['DELETE'])
def remove_product_from_order(order_id, product_id):
    order = db.session.get(Order, order_id)
    product = db.session.get(Product, product_id)

    if not order:
        return jsonify({"message": "Order not found"}), 404

    if not product:
        return jsonify({"message": "Product not found"}), 404

    if product in order.products:
        order.products.remove(product)
        db.session.commit()
        return jsonify({"message": "Product removed from order successfully"}), 200
    else:
        return jsonify({"message": "Product not associated with this order"}), 400

@app.route('/orders/user/<int:user_id>', methods=['GET'])
def get_orders_by_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"message": "User not found"}), 404

    orders = db.session.query(Order).filter(Order.user_id == user_id).all()
    return order_schema.jsonify(orders, many=True), 200

@app.route('/orders/<int:order_id>/products', methods=['GET'])
def get_products_in_order(order_id):
    order = db.session.get(Order, order_id)
    if not order:
        return jsonify({"message": "Order not found"}), 404

    return product_schema.jsonify(order.products, many=True), 200

#POST /orders to create a new order for user.


with app.app_context():
    db.create_all()
    print("Tables created successfully!")

if __name__ == "__main__":
    app.run(debug=True)

