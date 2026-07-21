# E-Commerce API

## Overview

This project is a RESTful API built with Flask, SQLAlchemy, Marshmallow, and MySQL. It allows users to manage customers, products, and orders while demonstrating one-to-many and many-to-many database relationships.

The API supports full CRUD operations for users and products, as well as creating orders and managing the products within each order.

---

## Technologies Used

- Python 3
- Flask
- Flask SQLAlchemy
- Flask Marshmallow
- Marshmallow
- MySQL
- SQLAlchemy ORM
- MySQL Connector
- Postman

---

## Database Relationships

### User → Order
- One user can have many orders.
- Each order belongs to one user.

### Order ↔ Product
- An order can contain many products.
- A product can belong to many orders.
- This relationship is managed through an association table.

---

## API Endpoints

### Users

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /users | Retrieve all users |
| GET | /users/<id> | Retrieve a single user |
| POST | /users | Create a user |
| PUT | /users/<id> | Update a user |
| DELETE | /users/<id> | Delete a user |

---

### Products

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /products | Retrieve all products |
| GET | /products/<id> | Retrieve a single product |
| POST | /products | Create a product |
| PUT | /products/<id> | Update a product |
| DELETE | /products/<id> | Delete a product |

---

### Orders

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /orders | Create a new order |
| POST | /orders/<order_id>/add_product/<product_id> | Add a product to an order |
| DELETE | /orders/<order_id>/remove_product/<product_id> | Remove a product from an order |
| GET | /orders/user/<user_id> | Retrieve all orders for a user |
| GET | /orders/<order_id>/products | Retrieve all products in an order |

---

## Example JSON Requests

### Create User

```json
{
    "name": "John Doe",
    "address": "123 Main Street",
    "email": "john@email.com"
}
```

### Create Product

```json
{
    "name": "Laptop",
    "price": 999.99
}
```

### Create Order

```json
{
    "order_date": "2026-07-19",
    "user_id": 1
}
```

---

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/ecommerce_api.git
```

Navigate into the project folder:

```bash
cd ecommerce_api
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment:

Windows

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Environment Variables

Create a `.env` file in the project root and add:

```text
DATABASE_URL=your_database_connection_string
```

Example:

```text
DATABASE_URL=mysql+mysqlconnector://username:password@localhost:3307/ecommerce_api
```

---

## Running the Application

Start the Flask application:

```bash
python main.py
```

The API will run locally at:

```
http://127.0.0.1:5000
```

---

## Testing

This project was tested using Postman.

The following functionality was verified:

- User CRUD operations
- Product CRUD operations
- Order creation
- Adding products to an order
- Removing products from an order
- Retrieving orders by user
- Retrieving products within an order

---

## Author

Darwin Rubio
