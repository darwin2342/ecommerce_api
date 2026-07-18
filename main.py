from __future__ import annotations

from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)
from sqlalchemy import ForeignKey, Table, Column, String, select
from marshmallow import ValidationError
from typing import List, Optional
# Initialize Flask app
app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:Swqhx123!%40@127.0.0.1:3307/ecommerce_api'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(app, model_class=Base)
db.init_app(app)
ma=Marshmallow(app)

user_order_association = Table(
    'user_orders',
    db.Column("user_id", db.Integer, db.ForeignKey("users.id"), primary_key=True),
    db.Column("order_id", db.Integer, db.ForeignKey("orders.id"), primary_key=True)
)

order_product_association = Table(
    'order_products',
    db.Column("order_id", db.Integer, db.ForeignKey("orders.id"), primary_key=True),
    db.Column("product_id", db.Integer, db.ForeignKey("products.id"), primary_key=True)
)



class User_Table(db.Model):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    address: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    orders: Mapped[List[Order_Table]] = relationship(
        secondary=user_order_association,
        back_populates="users"
    )



class Order_Table(db.Model):
    __tablename__ = 'orders'
    id: Mapped[int] = mapped_column(primary_key=True)
    order_date: Mapped[str] = mapped_column(String(50), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), nullable=False)

    users: Mapped[List[User_Table]] = relationship(
        secondary=user_order_association,
        back_populates="orders"
    )

    products: Mapped[List[Product_Table]] = relationship(
        secondary=order_product_association,
        back_populates="orders"
    )

class Product_Table(db.Model):
    __tablename__ = 'products'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    price: Mapped[float] = mapped_column(nullable=False)
    orders: Mapped[List[Order_Table]] = relationship(
        secondary=order_product_association,
        back_populates="products"
    )

class UserSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = User_Table
        load_instance = True

class OrderSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Order_Table
        load_instance = True

class ProductSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Product_Table
        load_instance = True

user_schema = UserSchema()
users_schema = UserSchema(many=True) 

product_schema = ProductSchema()
products_schema = ProductSchema(many=True)

order_schema = OrderSchema()
orders_schema = OrderSchema(many=True)


@app.route('/users', methods=['GET'])
def get_users():
    query = select(User_Table)
    users = db.session.execute(query).scalars().all()

    return users_schema.jsonify(users), 200

@app.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = db.session.get(User_Table, user_id)
    return user_schema.jsonify(user), 200 if user else (jsonify({"message": "User not found"}), 404)

@app.route('/users', methods=['POST'])
def create_user():
    try:
        user_data = user_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    new_user = User_Table(name = user_data['name'], address = user_data['address'], email = user_data['email'])
    db.session.add(new_user)
    db.session.commit()

    return user_schema.jsonify(new_user), 201

if __name__ == "__main__":
    app.run(debug=True)