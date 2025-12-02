# Food Delivery System

A food delivery backend API built with Django, PostgreSQL, Redis, Docker, and Celery.

## Features

-   **User Management**: Custom user model with JWT authentication (customers, restaurant owners, delivery drivers)
-   **Restaurant Management**: CRUD operations for restaurants, categories, and menu items
-   **Order Management**: Place orders, track order status, assign delivery drivers
-   **Task Management**: CRUD operations for order-related tasks with status tracking
-   **Caching**: Redis caching for improved performance
-   **Background Tasks**: Celery for asynchronous task processing
-   **Containerization**: Docker and Docker Compose for easy deployment
-   **API Documentation**: RESTful API with filtering, searching, and pagination

## Technologies Used

-   **Django 5.2.8**: Python web framework
-   **Django REST Framework**: API development
-   **PostgreSQL**: Primary database
-   **Redis**: Caching and message broker
-   **Celery**: Background task processing
-   **Docker**: Containerization
-   **JWT**: Authentication

## Project Structure

```
food-delivery-system/
├── food_delivery_system/    # Main project settings
├── users/                   # User authentication and profiles
├── restaurants/             # Restaurant and menu management
├── orders/                  # Order processing and tracking
├── tasks/                   # Task management
├── docker-compose.yml       # Docker services configuration
├── Dockerfile              # Docker image definition
└── requirements.txt        # Python dependencies
```

## Quick Start

### Option 1: Using Docker (Recommended)

1. **Clone and navigate to the project**:

    ```bash
    cd food-delivery-system
    ```

2. **Create environment file**:

    ```bash
    copy .env.example .env
    ```

3. **Build and start services**:

    ```bash
    docker-compose up --build
    ```

4. **Run migrations** (in a new terminal):

    ```bash
    docker-compose exec web python manage.py migrate
    ```

5. **Create superuser**:

    ```bash
    docker-compose exec web python manage.py createsuperuser
    ```

6. **Access the application**:
    - API: http://localhost:8000/api/
    - Admin: http://localhost:8000/admin/

### Option 2: Local Development

1. **Install PostgreSQL and Redis** locally

2. **Create virtual environment**:

    ```bash
    python -m venv venv
    venv\Scripts\activate  # Windows
    ```

3. **Install dependencies**:

    ```bash
    pip install -r requirements.txt
    ```

4. **Create .env file** from .env.example and update settings

5. **Run migrations**:

    ```bash
    python manage.py migrate
    ```

6. **Create superuser**:

    ```bash
    python manage.py createsuperuser
    ```

7. **Start development server**:

    ```bash
    python manage.py runserver
    ```

8. **Start Celery worker** (new terminal):
    ```bash
    celery -A food_delivery_system worker --loglevel=info
    ```

## API Endpoints

### Authentication

-   `POST /api/users/register/` - Register new user
-   `POST /api/users/login/` - Login (get JWT tokens)
-   `POST /api/users/token/refresh/` - Refresh access token
-   `POST /api/users/logout/` - Logout
-   `GET/PUT /api/users/profile/` - User profile

### Restaurants

-   `GET /api/restaurants/` - List all restaurants
-   `POST /api/restaurants/` - Create restaurant
-   `GET /api/restaurants/{id}/` - Get restaurant details with menu
-   `PUT /api/restaurants/{id}/` - Update restaurant
-   `DELETE /api/restaurants/{id}/` - Delete restaurant
-   `GET /api/restaurants/{id}/menu/` - Get restaurant menu

### Categories

-   `GET /api/categories/` - List categories
-   `POST /api/categories/` - Create category
-   `GET /api/categories/{id}/` - Get category details
-   `PUT /api/categories/{id}/` - Update category
-   `DELETE /api/categories/{id}/` - Delete category

### Menu Items

-   `GET /api/menu-items/` - List menu items
-   `POST /api/menu-items/` - Create menu item
-   `GET /api/menu-items/{id}/` - Get menu item details
-   `PUT /api/menu-items/{id}/` - Update menu item
-   `DELETE /api/menu-items/{id}/` - Delete menu item

### Orders

-   `GET /api/orders/` - List orders (filtered by user role)
-   `POST /api/orders/` - Create new order
-   `GET /api/orders/{id}/` - Get order details
-   `PUT /api/orders/{id}/` - Update order
-   `DELETE /api/orders/{id}/` - Delete order
-   `POST /api/orders/{id}/update_status/` - Update order status
-   `GET /api/orders/{id}/track/` - Track order

### Tasks

-   `GET /api/tasks/` - List user's tasks
-   `POST /api/tasks/` - Create new task
-   `GET /api/tasks/{id}/` - Get task details
-   `PUT /api/tasks/{id}/` - Update task
-   `DELETE /api/tasks/{id}/` - Delete task
-   `POST /api/tasks/{id}/mark_delivered/` - Mark task as delivered
-   `POST /api/tasks/{id}/mark_pending/` - Mark task as pending

## Filtering & Search

All list endpoints support:

-   **Filtering**: `?status=pending&category=food`
-   **Search**: `?search=pizza`
-   **Ordering**: `?ordering=-created_at`
-   **Pagination**: `?page=2`

## Example API Usage

### Register a User

```bash
curl -X POST http://localhost:8000/api/users/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "SecurePass123!",
    "password2": "SecurePass123!",
    "first_name": "John",
    "last_name": "Doe",
    "user_type": "customer",
    "phone_number": "1234567890",
    "address": "123 Main St"
  }'
```

### Login

```bash
curl -X POST http://localhost:8000/api/users/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "SecurePass123!"
  }'
```

### Create Task (with authentication)

```bash
curl -X POST http://localhost:8000/api/tasks/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "title": "Order Pizza",
    "description": "Order large pepperoni pizza",
    "category": "food",
    "status": "pending"
  }'
```

### Place Order

```bash
curl -X POST http://localhost:8000/api/orders/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "restaurant": 1,
    "delivery_address": "123 Main St",
    "delivery_instructions": "Ring doorbell",
    "items": [
      {
        "menu_item_id": 1,
        "quantity": 2,
        "special_instructions": "Extra cheese"
      }
    ]
  }'
```

## Docker Services

-   **web**: Django application (port 8000)
-   **db**: PostgreSQL database (port 5432)
-   **redis**: Redis cache (port 6379)
-   **celery**: Background task worker
-   **celery-beat**: Periodic task scheduler

## Environment Variables

See `.env.example` for all available configuration options.

## Development

### Run Tests

```bash
python manage.py test
```

### Create Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Collect Static Files

```bash
python manage.py collectstatic
```

## Production Deployment

1. Set `DEBUG=False` in production
2. Use strong `SECRET_KEY`
3. Configure proper `ALLOWED_HOSTS`
4. Use environment-specific database credentials
5. Enable HTTPS
6. Use production WSGI server (Gunicorn included)

## License

[MIT License](LICENSE)
