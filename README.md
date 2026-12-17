
# 📚 BookNest - Bookstore Management System

## Project Overview

BookNest is a full-stack web-based Bookstore Management System developed using Python, Django, and MySQL. It provides an online platform for customers to browse books, manage shopping carts, place orders, and manage their accounts.

The system also provides administrative features for managing books, inventory, customers, orders, and sales reports.

## Developer Information

- **Developer:** Gaurav Mahajan
- **Course:** BE Computer Engineering
- **Project:** Bookstore Management System

## Technologies Used

- Python
- Django
- MySQL
- Django REST Framework
- HTML5
- CSS3
- JavaScript
- Bootstrap
- Chart.js
- OpenPyXL
- Git and GitHub

## Project Features

### Customer Module

- User Registration and Login
- User Profile Management
- Forgot and Change Password
- Book Catalog
- Book Search and Filtering
- Book Details
- Shopping Cart
- Wishlist Management
- Checkout System
- Order History
- Book Ratings and Reviews

### Admin Module

- Book Management
- Author Management
- Genre Management
- Customer Management
- Inventory Management
- Low Stock Monitoring
- Order Management
- Sales Dashboard
- Excel Report Export

### REST API

- Books API
- Authors API
- Genres API
- Reviews API
- Search and Filtering
- Role-Based API Permissions

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/mahajan33/Bookstore_Management.git
cd Bookstore_Management
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Create MySQL Database

```sql
CREATE DATABASE bookstore_db;
```

### 6. Configure Environment Variables

Create a `.env` file in the project root directory.

```env
DB_NAME=bookstore_db
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_HOST=127.0.0.1
DB_PORT=3306
```

Configure any additional environment variables required by your local settings and payment integration.

### 7. Apply Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 8. Create Admin User

```bash
python manage.py createsuperuser
```

### 9. Run the Project

```bash
python manage.py runserver
```

## Application URLs

| Module | URL |
|---|---|
| Homepage | http://127.0.0.1:8000/ |
| Book Catalog | http://127.0.0.1:8000/books/ |
| Admin Panel | http://127.0.0.1:8000/admin/ |
| REST API | http://127.0.0.1:8000/api/ |
| Sales Dashboard | http://127.0.0.1:8000/sales-dashboard/ |

## Security

- Django Authentication
- CSRF Protection
- Password Hashing
- Role-Based Access Control
- Environment Variable Configuration

## GitHub Repository

https://github.com/mahajan33/Bookstore_Management

## Conclusion

BookNest demonstrates full-stack web development using Python, Django, MySQL, REST APIs, database management, authentication, inventory management, and e-commerce workflows.

---

Developed by Gaurav Mahajan
