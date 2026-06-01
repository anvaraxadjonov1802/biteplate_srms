# BitePlate Smart Restaurant Management System

## Project Overview

BitePlate Smart Restaurant Management System is a Django REST API prototype developed for Unit 27: Advanced Programming. The system is designed for a restaurant chain that wants to replace paper-based processes with a modern software solution. The prototype demonstrates object-oriented programming principles, UML-based design, and the practical use of design patterns in a real-world restaurant scenario.

The system supports table management, menu listing, order creation, kitchen queue control, billing, pricing strategies, and order history recording.

## Technologies Used

* Python
* Django
* Django REST Framework
* SQLite
* PlantUML
* Postman or browser-based API testing

## Reason for Choosing Python and Django

Python was selected because it is readable, beginner-friendly, and widely used for backend development. Django REST Framework was chosen because it makes it easier to build structured API endpoints and demonstrate the system through real HTTP requests. This approach is suitable for the BitePlate scenario because restaurant operations such as placing orders, preparing food, generating bills, and viewing reports can be clearly represented as API actions.

## Main Features

* Create demo staff, tables, and menu items
* View available tables
* Seat a customer at a table
* View menu items
* Create an order with multiple items
* View the kitchen queue
* Prepare or cancel an order using the Command Pattern
* Undo the last kitchen action
* Generate a bill using different pricing strategies
* Save completed orders to the order history log
* View order history and top ordered item

## Design Patterns Implemented

### Command Pattern

The Command Pattern is used in the kitchen queue. Kitchen actions such as preparing or cancelling an order are encapsulated as command objects. Each command has `execute()` and `undo()` methods. This makes it possible to reverse the last kitchen action.

Implemented classes:

* `KitchenCommand`
* `PrepareOrderCommand`
* `CancelOrderCommand`
* `KitchenQueue`

### Singleton Pattern

The Singleton Pattern is used in the `OrderHistoryLog` service. It ensures that the system uses one global access point for writing and reading order history records. Every generated bill writes an order record into the history log.

Implemented class:

* `OrderHistoryLog`

### Strategy Pattern

The Strategy Pattern is used in the pricing engine. The billing system can switch between different pricing algorithms at runtime without changing the `Bill` model.

Implemented strategies:

* `StandardPricing`
* `HappyHourPricing`
* `LoyaltyCardPricing`

## Project Structure

```text
biteplate_srms/
│
├── config/
│   ├── settings.py
│   └── urls.py
│
├── restaurant/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── services/
│       ├── pricing.py
│       ├── kitchen_commands.py
│       ├── history_log.py
│       └── billing.py
│
├── portfolio/
│   ├── diagrams/
│   ├── screenshots/
│   └── documents/
│
├── README.md
├── EVALUATION.md
├── requirements.txt
└── manage.py
```

## Setup Instructions

### 1. Create and activate virtual environment

```bash
python -m venv venv
venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Start development server

```bash
python manage.py runserver
```

The API will run at:

```text
http://127.0.0.1:8000/
```

## API Endpoints

### Create demo data

```text
POST /api/seed/
```

### View staff

```text
GET /api/staff/
```

### View tables

```text
GET /api/tables/
```

### Seat customer

```text
POST /api/tables/1/seat/
```

### Clear table

```text
POST /api/tables/1/clear/
```

### View menu

```text
GET /api/menu/
```

### Create order

```text
POST /api/orders/create/
```

Example request body:

```json
{
  "table_id": 1,
  "waiter_id": 1,
  "items": [
    {
      "menu_item_id": 1,
      "quantity": 2,
      "special_note": "No onion"
    },
    {
      "menu_item_id": 2,
      "quantity": 1,
      "special_note": "Medium spicy"
    }
  ]
}
```

### View kitchen queue

```text
GET /api/kitchen/queue/
```

### Prepare order

```text
POST /api/kitchen/1/prepare/
```

### Cancel order

```text
POST /api/kitchen/1/cancel/
```

### Undo last kitchen action

```text
POST /api/kitchen/undo/
```

### Generate bill

```text
POST /api/bills/1/generate/
```

Example request body:

```json
{
  "strategy": "happy_hour"
}
```

Supported pricing strategies:

```text
standard
happy_hour
loyalty
```

### View order history

```text
GET /api/history/
```

### View top ordered item

```text
GET /api/history/top-item/
```

## Testing Evidence

The following screenshots are included in the portfolio:

1. Demo data creation
2. Table seating
3. Order creation
4. Kitchen queue
5. Prepare order
6. Bill generation
7. Order history log
8. Top ordered item

## Conclusion

This prototype demonstrates how object-oriented programming and design patterns can be applied to a restaurant management system. The Command Pattern supports flexible kitchen operations, the Strategy Pattern supports dynamic pricing, and the Singleton Pattern provides centralised order history access. The system can be extended in the future with authentication, role-based permissions, real-time notifications, and a frontend interface.
