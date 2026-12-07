# 🍔 Food Ordering Telegram Bot

A Telegram food ordering bot developed with Python. Users can register, browse food categories, select products, manage their shopping cart, and make payments directly through Telegram.

## 🚀 Features

- 👤 User registration
- 📱 Phone number sharing
- 📍 Location sharing
- 📋 Food menu navigation
- 🌯 Product categories:
  - Lavash
  - Burgers
  - Shashlik
  - Sushi
- 🛒 Shopping cart management
- ➕ Increase product quantity
- ➖ Decrease product quantity
- 💰 Automatic total price calculation
- 💳 Telegram Payments integration
- ⚙️ Profile settings
- ✏️ Edit personal information
- 🗄️ SQLite database integration

## 🛠️ Technologies

- Python
- python-telegram-bot
- SQLite3
- Telegram Bot API
- Telegram Payments
- Python ConversationHandler
- InlineKeyboardMarkup
- ReplyKeyboardMarkup

## 📁 Project Structure

```text
food-ordering-bot/
│
├── main.py       # Main bot application
├── db.py         # Database operations
├── users.db      # SQLite database (created automatically)
├── Lavash.jpg    # Product image (required)
└── README.md     # Project documentation
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/food-ordering-bot.git
```

### 2. Navigate to the project directory

```bash
cd food-ordering-bot
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

Activate the environment:

**Windows**
```bash
venv\Scripts\activate
```

**Linux / macOS**
```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install python-telegram-bot==13.15
```

### 5. Configure the bot

Create your Telegram bot using [@BotFather](https://t.me/BotFather).

Configure your bot token and payment provider token securely in your environment.

### 6. Run the bot

```bash
python main.py
```

## 🗄️ Database

The project uses SQLite3 to store application data.

**Database tables:**

- `users` – Telegram user information, phone numbers and locations.
- `categories` – Food categories.
- `products` – Product names, prices, descriptions and images.

## 💳 Payment System

The bot integrates Telegram Payments to process food orders.

Payment workflow:

1. User selects products.
2. Products are added to the shopping cart.
3. The bot calculates the total amount.
4. User confirms the order.
5. Telegram sends an invoice.
6. The bot processes the payment confirmation.

## 🎯 Project Purpose

This project was developed to practice Python backend development and Telegram Bot API integration.

It demonstrates practical experience with:

- Database management
- CRUD operations
- Python functions and modules
- ConversationHandler
- CallbackQueryHandler
- User registration
- Shopping cart logic
- Payment integration
- Asynchronous concepts in bot development

## 👨‍💻 Author

**Ramazan Raimbekov**

Backend Developer

**Tech Stack:** Python | Django | FastAPI | SQLite | REST API | Git | GitHub

---

⭐ If you like this project, don't forget to give it a star!
