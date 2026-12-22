# Enhanced E-commerce Assistant Chatbot

```{=html}
<p align="center">
```
`<strong>`{=html}Browse. Ask. Shop
Smarter.`</strong>`{=html}`<br />`{=html} An intelligent e-commerce
chatbot that helps customers discover products, manage their shopping
cart and interact with an online store.
```{=html}
</p>
```
```{=html}
<p align="center">
```
`<img src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white" alt="Python" />`{=html}
`<img src="https://img.shields.io/badge/Backend-Flask-000000?logo=flask&logoColor=white" alt="Flask" />`{=html}
`<img src="https://img.shields.io/badge/Chatbot-Dialogflow%20ES-FF9800?logo=dialogflow&logoColor=white" alt="Dialogflow" />`{=html}
`<img src="https://img.shields.io/badge/Frontend-HTML%20%7C%20CSS%20%7C%20JavaScript-E34F26" alt="Frontend" />`{=html}
`<img src="https://img.shields.io/badge/Data-JSON-000000?logo=json&logoColor=white" alt="JSON" />`{=html}
```{=html}
</p>
```

------------------------------------------------------------------------

## Overview

**Enhanced E-commerce Assistant Chatbot** is an intelligent shopping
assistant designed to improve the online shopping experience through
conversational interaction.

Customers can communicate with the chatbot using natural language to
explore products, check prices, find products within a budget, manage
shopping cart operations and get assistance with orders.

The system combines a customer-facing shopping interface, Flask backend
and Dialogflow ES to process user messages and handle e-commerce
operations.

------------------------------------------------------------------------

## Features

  -----------------------------------------------------------------------
  Module                              Features
  ----------------------------------- -----------------------------------
  Shopping Interface                  Interactive product catalog and
                                      chatbot interface

  Product Management                  View products, categories, details
                                      and prices

  Smart Product Search                Search products using customer
                                      messages

  Budget-Based Recommendations        Find products within a specified
                                      budget

  Shopping Cart                       Add, remove and manage cart items

  Order Management                    Place orders and manage order
                                      information

  Order Tracking                      Retrieve order-related information

  Chatbot Integration                 Natural language processing through
                                      Dialogflow ES

  Backend API                         Flask-based API endpoints for
                                      frontend communication

  Data Storage                        JSON-based product and order
                                      storage
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## System Architecture

The application follows a modular client-server architecture.

``` text
Customer
   |
   v
E-commerce Frontend
(HTML, CSS, JavaScript)
   |
   v
Flask Backend
   |
   +----------------------+
   |                      |
   v                      v
Chat API              E-commerce APIs
   |                      |
   v                      +------------------+
Dialogflow ES             |                  |
   |                      v                  v
   v                Product Services    Order Services
Intent Detection         |                  |
   |                     v                  v
   +--------------> JSON Data Storage <-----+
                     Products & Orders
```

------------------------------------------------------------------------

## Core Modules

### 1. Product Management

The product module manages the available product catalog.

-   Displays available products.
-   Provides product information and prices.
-   Supports product searches.
-   Helps customers find products by category.
-   Supports product recommendations based on budget.

### 2. Shopping Cart Management

The cart module allows customers to manage their selected products.

-   Add products to the cart.
-   Remove products from the cart.
-   Update cart quantities.
-   Calculate cart totals.
-   Review selected products before checkout.

### 3. Order Management

The order module handles customer orders.

-   Processes customer order information.
-   Stores order records.
-   Retrieves order information.
-   Supports order tracking functionality.

### 4. Dialogflow Chatbot Integration

Dialogflow ES processes customer messages and identifies their intended
actions.

-   Detects customer intents.
-   Extracts relevant information from messages.
-   Generates conversational responses.
-   Connects chatbot requests with Flask backend APIs.

### 5. Backend API

The Flask backend connects the frontend, chatbot and business logic.

-   Handles HTTP requests.
-   Processes product-related operations.
-   Manages cart and order operations.
-   Communicates with Dialogflow ES.
-   Returns responses in JSON format.

------------------------------------------------------------------------

## Technologies Used

  Technology                    Responsibility
  ----------------------------- --------------------------------------------------
  Python                        Backend application and business logic
  Flask                         Backend framework and REST API
  Dialogflow ES                 Natural language processing and intent detection
  HTML                          Frontend structure
  CSS                           Interface styling
  JavaScript                    Frontend interaction and API communication
  JSON                          Product and order data storage
  Google Cloud Dialogflow SDK   Communication with Dialogflow
  Pytest                        Backend testing

------------------------------------------------------------------------

## Repository Structure

``` text
ecommerce-assistant-chatbot/
│
├── backend/
│   ├── app/
│   │   ├── data/
│   │   │   ├── products.json
│   │   │   └── orders.json
│   │   │
│   │   ├── routes/
│   │   │   ├── cart_routes.py
│   │   │   ├── chat_routes.py
│   │   │   ├── order_routes.py
│   │   │   ├── product_routes.py
│   │   │   └── webhook_routes.py
│   │   │
│   │   ├── services/
│   │   │   ├── order_service.py
│   │   │   └── product_service.py
│   │   │
│   │   ├── __init__.py
│   │   └── config.py
│   │
│   ├── tests/
│   │   ├── test_orders.py
│   │   ├── test_products.py
│   │   └── test_tracking.py
│   │
│   ├── requirements.txt
│   └── run.py
│
├── frontend/
│   └── index.html
│
├── docs/
│   └── screenshots/
│
├── .gitignore
└── README.md
```

------------------------------------------------------------------------

## Setup and Installation

You need Python 3, pip, Git and a web browser.

### 1. Clone the Repository

``` bash
git clone https://github.com/rasibarshad-23/ecommerce-assistant-chatbot.git
cd ecommerce-assistant-chatbot
```

### 2. Create a Virtual Environment

**Windows PowerShell:**

``` powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
```

**macOS / Linux:**

``` bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

``` bash
pip install -r backend/requirements.txt
```

------------------------------------------------------------------------

## Dialogflow Configuration

The chatbot uses Dialogflow ES for natural language understanding.

1.  Create or open a Dialogflow ES agent.
2.  Configure the required intents and training phrases.
3.  Set up the required fulfillment responses.
4.  Configure Google Cloud authentication for the Dialogflow API.
5.  Make the service account credentials available to the backend
    securely.

Set the credentials environment variable before running the backend.

**Windows PowerShell:**

``` powershell
$env:GOOGLE_APPLICATION_CREDENTIALS="C:\\path\\to\\service-account.json"
```

**macOS / Linux:**

``` bash
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account.json"
```

Do not commit service account credentials or private keys to GitHub.

------------------------------------------------------------------------

## Execution

### 1. Start the Flask Backend

From the project root:

``` powershell
python backend/run.py
```

### 2. Open the Frontend

Open the following file in your browser:

``` text
frontend/index.html
```

Ensure the Flask backend is running before using chatbot features that
require API communication.

------------------------------------------------------------------------

## Chatbot Capabilities

Customers can interact with the assistant using natural language.

Examples of supported shopping requests:

  Customer Message              Expected Functionality
  ----------------------------- -------------------------------
  Show me available laptops     Product search
  Find a mobile under 50000     Budget-based recommendations
  Show me all phones            Category-based product search
  Add this product to my cart   Cart management
  Show my cart                  Cart review
  Place my order                Order processing
  Track my order                Order information retrieval

*Actual responses depend on configured Dialogflow intents, backend
functionality and available product/order data.*

------------------------------------------------------------------------

## API Integration

The frontend communicates with the Flask backend through HTTP requests.

The backend provides modular routes for:

-   Product operations
-   Shopping cart operations
-   Order operations
-   Chatbot communication
-   Dialogflow webhook handling

The chatbot communication endpoint is:

``` text
POST /api/chat
```

Example request:

``` json
{
  "message": "Show me a mobile under 50000"
}
```

The backend processes the message through Dialogflow ES and returns a
JSON response.

------------------------------------------------------------------------

## Data Storage

The application uses JSON files for storing basic e-commerce
information.

  File            Purpose
  --------------- ---------------------------------------
  products.json   Product catalog and product details
  orders.json     Order records and related information

This approach provides lightweight data storage for the project without
requiring a separate database server.

------------------------------------------------------------------------

## Testing

The backend includes automated tests using Pytest.

Run the tests from the project root:

``` bash
pytest backend/tests -v
```

Tests cover product operations, order functionality and order tracking.

------------------------------------------------------------------------

## Future Enhancements

-   Integration with a relational database.
-   Customer authentication and account management.
-   More advanced product recommendations.
-   Payment gateway integration.
-   Improved order tracking.
-   Multilingual chatbot support.
-   Deployment to a cloud hosting platform.

------------------------------------------------------------------------

## Academic Project

```{=html}
<p align="center">
```
`<strong>`{=html}Enhanced E-commerce Assistant
Chatbot`</strong>`{=html}`<br />`{=html} E-commerce Automation and
Conversational Shopping Experience`<br />`{=html}`<br />`{=html}
`<sub>`{=html}Making Online Shopping Smarter and Simpler.`</sub>`{=html}
```{=html}
</p>
```
