# BhashaBiz 🇮🇳
### Your Business. Your Language. Your AI.

BhashaBiz is a multilingual, voice-enabled digital business assistant designed to help small shop owners and local businesses manage their daily operations using simple Hindi and English commands.

It bridges the digital accessibility gap by allowing business owners to manage inventory, record sales, maintain customer credit accounts (Digital Khata), and track payments without needing complex software or technical knowledge.

---

## 🌟 Problem Statement

Millions of small businesses and local retailers still rely on handwritten registers and manual calculations to manage their daily operations.

Traditional business management software often presents challenges:

- Complex interfaces and technical terminology.
- Limited support for regional languages.
- Time-consuming manual bookkeeping.
- Difficulty tracking customer credit and outstanding payments.
- Poor inventory visibility.
- Limited access to affordable digital business tools.

BhashaBiz aims to make digital business management more accessible through natural language interaction.

---

## 💡 Our Solution

BhashaBiz provides a simple, multilingual interface through which shop owners can interact with their business data using voice or text.

Instead of navigating complicated forms, users can give commands such as:

- `2 kg chawal becha`
- `Ramesh ko 200 udhar diya`
- `Ramesh ka kitna udhaar baaki hai?`
- `Chawal ka stock kitna bacha hai?`
- `Ramesh ko payment reminder bhejo`

The backend interprets supported commands, generates a transaction preview, and requests confirmation before making changes to the database.

---

## ✨ Features

### 1. Voice-Enabled Business Assistant
- Browser-based voice recognition.
- Hindi and English command interface.
- Text-based command input.
- Natural-language command interpretation using a rule-based parser.

### 2. Digital Khata
- Maintain customer accounts.
- Track outstanding credit balances.
- Record customer payments.
- View customer-wise financial information.

### 3. Smart Inventory Management
- Maintain product information.
- Track available stock.
- Store product prices and measurement units.
- Identify products with low inventory.

### 4. Sales and Transaction Management
- Record product sales.
- Calculate transaction amounts using stored product prices.
- Support credit transactions.
- Validate available stock before completing sales.
- Preview and confirm transactions before database updates.

### 5. Payment Reminders
- Identify customers with outstanding balances.
- Generate payment reminder messages.
- Maintain a history of simulated WhatsApp reminders.

**Note:** WhatsApp reminders are simulated in the current prototype. Actual message delivery requires WhatsApp Business API integration.

### 6. Business Dashboard
- Today's recorded sales.
- Total outstanding customer credit.
- Low-stock product count.
- Customer ledger.
- Inventory overview.
- Recent transaction history.

### 7. Persistent Data Storage
- SQLite database.
- Persistent customer and product records.
- Transaction history.
- Voice command logs.
- Pending transaction records.

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML5 |
| Styling | CSS3 |
| Frontend Logic | JavaScript |
| Voice Recognition | Web Speech API |
| Backend | Python |
| API Framework | FastAPI |
| Database | SQLite |
| Data Validation | Pydantic |
| API Communication | REST API / JSON |

---

## 🏗️ System Architecture

```text
                BUSINESS OWNER
                       |
                       v
          +--------------------------+
          |       FRONTEND           |
          |                          |
          |     HTML + CSS           |
          |       JavaScript         |
          |     Voice Input          |
          +--------------------------+
                       |
                       | HTTP Requests
                       | JSON Responses
                       v
          +--------------------------+
          |       FASTAPI            |
          |        BACKEND           |
          |                          |
          |   Command Processing     |
          |   Hindi/English Parser   |
          |   Transaction Validation|
          |   Confirmation System    |
          |   Business Logic         |
          +--------------------------+
                       |
                       v
          +--------------------------+
          |       SQLITE             |
          |                          |
          |      Customers           |
          |      Products            |
          |      Transactions        |
          |      Voice Logs          |
          |      Messages            |
          |      Pending Records     |
          +--------------------------+
```

---

## 📂 Project Structure

```text
BhashaBiz/
│
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   └── bhashabiz.db
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── README.md
└── .gitignore
```

The SQLite database is generated automatically when the backend starts.

---

## ⚙️ Installation and Setup

### Prerequisites

Make sure you have installed:

- Python 3.10 or later.
- pip (Python package manager).
- A modern web browser.
- Visual Studio Code (recommended).

### Step 1: Clone the Repository

```bash
git clone https://github.com/vaidehisingh5680-cell/BhashaBiz.git
```

Navigate to the project:

```bash
cd BhashaBiz
```

### Step 2: Set Up the Backend

Open a terminal:

```bash
cd backend
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

The backend will run at:

```text
http://127.0.0.1:8000
```

Access interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### Step 3: Start the Frontend

Open a second terminal.

Navigate to the frontend folder:

```bash
cd frontend
```

Start a local HTTP server:

```bash
python -m http.server 5500
```

Open the application:

```text
http://localhost:5500
```

**Important:** Keep both terminal windows running while using BhashaBiz.

---

## 🔄 How It Works

BhashaBiz follows a simple transaction workflow:

1. The business owner enters or speaks a command.
2. The frontend sends the command to the FastAPI backend.
3. The backend interprets the command using its rule-based parser.
4. Required business information is retrieved from SQLite.
5. The backend generates a transaction preview.
6. The user confirms or cancels the transaction.
7. On confirmation, the backend validates the operation and updates the database.
8. The frontend fetches updated dashboard information.

This confirmation-based approach helps prevent accidental transaction entries.

---

## 🧪 Example Commands

| Command | Function |
|---|---|
| `2 kg chawal becha` | Records a rice sale |
| `Ramesh ko 200 udhar diya` | Records customer credit |
| `Suresh ne 100 rupaye diye` | Records a customer payment |
| `Ramesh ka kitna udhaar baaki hai?` | Checks outstanding balance |
| `Chawal ka stock kitna bacha hai?` | Checks available inventory |
| `Ramesh ko payment reminder bhejo` | Creates a simulated reminder |

The parser currently supports a limited vocabulary of English and Romanized Hindi commands.

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks backend availability |
| POST | `/api/voice/process` | Processes a business command |
| POST | `/api/voice/confirm` | Confirms a pending transaction |
| DELETE | `/api/voice/cancel/{pending_id}` | Cancels a pending transaction |
| GET | `/api/summary` | Retrieves dashboard information |
| GET | `/api/customers` | Retrieves customer records |
| POST | `/api/customers` | Adds a customer |
| GET | `/api/products` | Retrieves inventory |
| POST | `/api/products` | Adds a product |
| PUT | `/api/products/{product_id}` | Updates a product |
| GET | `/api/transactions` | Retrieves transaction history |
| GET | `/api/messages` | Retrieves simulated reminders |

---

## 🔐 Data Integrity

BhashaBiz incorporates several basic safeguards:

- Transaction confirmation before database modification.
- Stock validation before completing a sale.
- Parameterized SQL queries.
- SQLite transactions for database operations.
- Persistent pending transaction records.
- Duplicate confirmation prevention.

The current prototype is intended for demonstration and development. Authentication, multi-business data isolation, production deployment security, and stronger financial validation are still required before real-world commercial use.

---

## 🚀 Future Scope

We aim to expand BhashaBiz into a more comprehensive digital business assistant.

Potential future improvements include:

- Support for additional Indian regional languages.
- Better multilingual speech recognition.
- AI-powered conversational business assistance.
- Advanced sales and profit analytics.
- Inventory demand forecasting.
- Automatic stock replenishment suggestions.
- Actual WhatsApp Business API integration.
- Offline-first transaction recording and synchronization.
- Customer and product management interfaces.
- Multi-user accounts and business-specific data isolation.
- Mobile-friendly Progressive Web App (PWA).

---

## 🎯 Our Vision

We believe technology should adapt to people, not the other way around.

BhashaBiz aims to empower local shop owners and small businesses by making digital tools accessible in the languages they already understand and use every day.

**Less paperwork. Less complexity. More accessible digital business management.**

---

## 👥 Team

Developed as a hackathon project.

**Project:** BhashaBiz  
**Tagline:** Your Business. Your Language. Your AI.

---

## 📄 License

This project is currently intended for educational and hackathon demonstration purposes.
