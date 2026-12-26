# Enhanced E-commerce Assistant Chatbot

<p align="center">
  <strong>Browse. Ask. Shop Smarter.</strong><br>
  An intelligent conversational shopping platform for product discovery, cart management and order processing.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Backend-Flask-black?logo=flask" alt="Flask">
  <img src="https://img.shields.io/badge/Chatbot-Dialogflow%20ES-orange?logo=dialogflow" alt="Dialogflow">
  <img src="https://img.shields.io/badge/Frontend-HTML%20%7C%20CSS%20%7C%20JavaScript-E34F26" alt="Frontend">
  <img src="https://img.shields.io/badge/Testing-Pytest-0A9EDC?logo=pytest" alt="Pytest">
</p>

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Key Features](#key-features)
3. [System Architecture](#system-architecture)
4. [Technologies Used](#technologies-used)
5. [Repository Structure](#repository-structure)
6. [Installation and Setup](#installation-and-setup)
7. [Dialogflow ES Configuration](#dialogflow-es-configuration)
8. [Running the Application](#running-the-application)
9. [Chatbot Intents](#chatbot-intents)
10. [Application API](#application-api)
11. [Data Storage](#data-storage)
12. [Order Processing Workflow](#order-processing-workflow)
13. [Testing](#testing)
14. [Security and Validation](#security-and-validation)
15. [Limitations](#limitations)
16. [Future Enhancements](#future-enhancements)

---

## Project Overview

**Enhanced E-commerce Assistant Chatbot** is an intelligent shopping assistant that combines a web-based shopping interface with a conversational AI chatbot.

The application enables customers to interact with an online store through both a graphical interface and natural language messages.

Customers can browse products, search by category, compare products, receive budget-based recommendations, manage shopping carts, apply discount coupons and place orders.

The system is developed using:

- **Frontend:** HTML, CSS and JavaScript
- **Backend:** Python and Flask
- **Conversational AI:** Dialogflow ES
- **Storage:** JSON files
- **Testing:** Pytest

The Flask backend connects the shopping interface with the product, cart, order and chatbot services.

---

## Key Features

| Module | Functionality |
|---|---|
| Shopping Interface | Interactive shopping website and product catalog |
| Product Management | Product information, prices, categories and stock |
| Product Search | Search products by name or category |
| Product Recommendations | Find products within a specified budget |
| Product Comparison | Compare product prices and stock availability |
| Shopping Cart | Add, remove and update product quantities |
| Coupon Management | Apply SAVE10 and WELCOME5 coupons |
| Checkout | Customer information validation and order placement |
| Order Management | Create, retrieve and manage customer orders |
| Stock Management | Automatically decrease stock after successful checkout |
| Order Tracking | Retrieve order status through the chatbot |
| Order Cancellation | Cancel eligible orders with phone verification |
| Chatbot Integration | Natural language processing through Dialogflow ES |
| Backend API | Flask endpoints for frontend and chatbot operations |

### Shopping Interface

- Product catalog with product information and prices.
- Interactive product details.
- Add-to-cart functionality.
- Cart drawer with quantity controls.
- Coupon application and removal.
- Chatbot interface integrated into the shopping page.
- Order confirmation screen with order details.

### Smart Shopping Assistant

The chatbot supports product discovery, recommendations, comparison and shopping operations through conversational messages.

### Checkout and Order Management

- Customer name, phone number and address validation.
- Automatic order ID generation.
- Order summary and discount calculation.
- Stock availability verification.
- Automatic stock deduction after order placement.

---

## System Architecture

The application follows a modular client-server architecture.

```text
                    CUSTOMER
                        |
                        v
              SHOPPING FRONTEND
             HTML / CSS / JavaScript
                        |
                        v
                  FLASK BACKEND
                        |
          +-------------+-------------+
          |             |             |
          v             v             v
      PRODUCT         CART          ORDER
      ROUTES          ROUTES        ROUTES
          |             |             |
          v             v             v
      PRODUCT         CART          ORDER
      SERVICE         DATA          SERVICE
          |             |             |
          +-------------+-------------+
                        |
                        v
                   JSON STORAGE

                        |
                        v
                    CHAT API
                        |
                        v
                  DIALOGFLOW ES
                        |
                        v
                  INTENT DETECTION
                        |
                        v
                 WEBHOOK FULFILLMENT
                        |
                        v
                  FLASK BACKEND
```

### Architecture Components

**Frontend:** Provides the customer-facing shopping experience and sends requests to the Flask backend.

**Flask Backend:** Handles API requests, business logic, product operations, cart operations and order processing.

**Dialogflow ES:** Detects customer intents and extracts relevant parameters from conversational messages.

**Webhook:** Connects Dialogflow fulfillment requests with the application's backend functionality.

**JSON Storage:** Maintains product records, order records and Dialogflow shopping cart data.

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming and business logic |
| Flask | Backend framework and HTTP APIs |
| Dialogflow ES | Intent detection and natural language processing |
| Google Cloud Dialogflow SDK | Communication with Dialogflow |
| HTML5 | Webpage structure |
| CSS3 | Styling and responsive interface |
| JavaScript | Frontend interaction and API communication |
| JSON | Lightweight data persistence |
| Pytest | Automated backend testing |
| ngrok | Exposing the local webhook through HTTPS during development |
| Git and GitHub | Version control and project hosting |

---

## Repository Structure

```text
ecommerce-assistant-chatbot/
|
+-- backend/
|   |
|   +-- app/
|   |   |
|   |   +-- data/
|   |   |   +-- products.json
|   |   |   +-- orders.json
|   |   |   +-- dialogflow_carts.json
|   |   |
|   |   +-- routes/
|   |   |   +-- cart_routes.py
|   |   |   +-- chat_routes.py
|   |   |   +-- order_routes.py
|   |   |   +-- product_routes.py
|   |   |   +-- webhook_routes.py
|   |   |
|   |   +-- services/
|   |   |   +-- order_service.py
|   |   |   +-- product_service.py
|   |   |
|   |   +-- __init__.py
|   |   +-- config.py
|   |
|   +-- tests/
|   |   +-- test_orders.py
|   |   +-- test_products.py
|   |   +-- test_tracking.py
|   |
|   +-- requirements.txt
|   +-- run.py
|
+-- frontend/
|   +-- index.html
|
+-- .gitignore
+-- README.md
```

---

## Installation and Setup

### Prerequisites

Make sure the following tools are installed:

- Python 3.x
- pip
- Git
- A modern web browser
- Google Cloud account for Dialogflow integration

### 1. Clone the Repository

```bash
git clone https://github.com/rasibarshad-23/ecommerce-assistant-chatbot.git

cd ecommerce-assistant-chatbot
```

### 2. Create a Virtual Environment

**Windows PowerShell**

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python -m venv .venv

source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r backend/requirements.txt
```

---

## Dialogflow ES Configuration

The chatbot uses Dialogflow ES to understand customer messages and identify the intended shopping operation.

### 1. Create a Dialogflow Agent

1. Open the Dialogflow ES console.
2. Create a new agent.
3. Select the appropriate Google Cloud project.
4. Configure the agent language.
5. Create the required intents.

### 2. Configure Google Cloud Authentication

1. Open Google Cloud Console.
2. Enable the Dialogflow API.
3. Create a service account with the required permissions.
4. Generate a JSON service account key.
5. Store the credentials securely on your computer.

Set the environment variable:

**Windows PowerShell**

```powershell
$env:GOOGLE_APPLICATION_CREDENTIALS="C:\path\to\service-account.json"
```

**macOS / Linux**

```bash
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account.json"
```

Do not upload service account keys or private credentials to GitHub.

### 3. Configure the Webhook

The Flask application exposes the Dialogflow webhook at:

```text
/webhook/
```

To expose the local Flask application through HTTPS during development, install and run ngrok:

```bash
ngrok http 5000
```

Copy the generated HTTPS forwarding URL.

In Dialogflow ES:

1. Open Fulfillment.
2. Enable Webhook.
3. Set the webhook URL to:

```text
https://YOUR-NGROK-DOMAIN/webhook/
```

4. Save the configuration.
5. Enable webhook fulfillment for the relevant intents.

Keep ngrok running while testing Dialogflow webhook integration.

---

## Running the Application

### 1. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 2. Start the Flask Backend

From the project root:

```powershell
python backend/run.py
```

Alternatively, use the virtual environment's Python executable:

```powershell
.\.venv\Scripts\python.exe backend\run.py
```

### 3. Open the Shopping Website

Open the following URL in your browser:

```text
http://127.0.0.1:5000/shop
```

**Important:** Open the website through the Flask server. Do not open `frontend/index.html` directly because the frontend depends on the backend API.

---

## Chatbot Intents

The Dialogflow ES webhook implements the following intent operations:

| Intent | Description |
|---|---|
| Product_Search | Search for products by name or category |
| Product_Recommendation | Recommend products within a customer's budget |
| Product_Comparison | Compare two products |
| Add_To_Cart | Add a product to the shopping cart |
| Remove_From_Cart | Remove a product or update its quantity |
| View_Cart | Display cart items and total |
| Apply_Coupon | Apply a supported discount coupon |
| Checkout | Process an order using customer and cart information |
| Track_Order | Retrieve an order's current status |
| Cancel_Order | Cancel an eligible order after phone verification |

### Example Customer Messages

| Customer Message | Expected Operation |
|---|---|
| Show me available laptops | Product search |
| Find a mobile under 50000 | Budget-based recommendation |
| Compare Samsung Galaxy A15 and Redmi Note 13 | Product comparison |
| Add Redmi Note 13 to my cart | Add to cart |
| Remove Redmi Note 13 from my cart | Remove from cart |
| Show my cart | Cart summary |
| Apply SAVE10 | Apply coupon |
| Place my order | Checkout |
| Track my order ORD-XXXXXXXXXX | Order tracking |
| Cancel my order ORD-XXXXXXXXXX | Order cancellation |

Actual responses depend on the configured Dialogflow intents, extracted parameters and available product/order data.

---

## Application API

The Flask backend exposes modular API routes for product, cart, order and chatbot operations.

### Chat API

```text
POST /api/chat
```

Example request:

```json
{
  "message": "Show me a mobile under 50000"
}
```

The backend sends the message to Dialogflow ES and returns the chatbot response.

### Dialogflow Webhook

```text
POST /webhook/
```

The webhook receives Dialogflow fulfillment requests containing intent information and extracted parameters.

It processes the request and returns a fulfillment response.

### Other Backend Route Modules

| Route Module | Responsibility |
|---|---|
| product_routes.py | Product-related operations |
| cart_routes.py | Shopping cart operations |
| order_routes.py | Order processing and order operations |
| chat_routes.py | Chatbot communication |
| webhook_routes.py | Dialogflow fulfillment |

---

## Data Storage

The application uses JSON files for lightweight data persistence.

| File | Purpose |
|---|---|
| products.json | Product catalog, prices and available stock |
| orders.json | Customer order records |
| dialogflow_carts.json | Dialogflow shopping cart sessions |

### Product Data

Product records contain information such as product ID, name, category, price and stock.

### Order Data

Order records contain:

- Order ID
- Customer information
- Ordered products
- Product quantities
- Subtotal
- Applied coupon
- Discount
- Final total
- Order status
- Creation date and time

### Cart Data

Dialogflow shopping carts are maintained separately using session-based identifiers.

JSON storage is suitable for this academic project and demonstration environment. A production application would benefit from a database system.

---

## Order Processing Workflow

The checkout process follows these steps:

1. Customer selects products and adds them to the cart.
2. The application validates customer checkout information.
3. Product availability and stock quantities are checked.
4. The subtotal is calculated.
5. An eligible coupon discount is applied.
6. The order record is created with a unique order ID.
7. Product stock is updated after successful order processing.
8. The customer receives an order confirmation.

### Supported Coupons

| Coupon | Discount |
|---|---:|
| SAVE10 | 10% |
| WELCOME5 | 5% |

Only supported coupon codes are accepted.

---

## Testing

The backend includes automated tests written using Pytest.

### Run the Test Suite

From the project root:

```powershell
python -m pytest backend/tests -v
```

Or:

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests -v
```

### Test Coverage Areas

- Product operations
- Product stock handling
- Order creation and processing
- Order retrieval
- Order tracking
- Order cancellation
- Input validation

**Latest verified result:** 38 tests passed.

---

## Security and Validation

The application includes basic validation and safeguards for its e-commerce operations.

- Customer checkout fields are validated.
- Pakistani mobile number formats are checked during website checkout.
- Invalid checkout information is rejected.
- Coupon codes are checked against supported coupons.
- Product stock is verified before order placement.
- Stock is restored if order creation fails after stock deduction.
- Order cancellation checks the registered phone number.
- Dialogflow cart data is separated by session identifier.
- Google Cloud credentials should be stored outside the repository.

These are project-level safeguards and do not replace a full production security audit.

---

## Limitations

- JSON files are used instead of a production database.
- The application is designed primarily for academic demonstration and local development.
- Payment gateway integration is not currently implemented.
- Customer authentication and account management are not implemented.
- A dedicated order tracking interface on the shopping website is not currently available; order tracking is supported through the chatbot.
- ngrok is used for local webhook testing rather than permanent production hosting.

---

## Future Enhancements

Potential improvements include:

1. Dedicated order tracking page on the shopping website.
2. Database integration using MySQL or PostgreSQL.
3. Customer registration and authentication.
4. Secure online payment gateway integration.
5. Advanced personalized product recommendations.
6. Multilingual chatbot support.
7. Cloud deployment and production monitoring.
8. Improved analytics and order reporting.

---

## Academic Project

**Project:** Enhanced E-commerce Assistant Chatbot

**Domain:** E-commerce Automation and Conversational AI

**Purpose:** To demonstrate the integration of conversational AI with an interactive online shopping platform.

<p align="center">
  <strong>Making Online Shopping Smarter and Simpler.</strong>
</p>
