# 🎨 Aesthetic Auctions — Backend

A **Django REST Framework** API powering a real-time auction platform, with full CRUD for auctions, user management, ratings, and bid validation logic.

> **Full-stack project** · Backend repo · [Frontend repo →](https://github.com/merygon/Aesthetic-Auctions-Frontend)

---

## ✨ API Features

- 🔐 **User authentication** — registration, login, session management
- 💸 **Auction management** — create, list, bid, close auctions with date validation
- ⭐ **Rating system** — users rate each other post-transaction
- 📋 **Postman collection** included for all endpoints

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Framework | Django + Django REST Framework |
| Language | Python 3 |
| Database | SQL (configurable) |
| Auth | Session-based |
| API Testing | Postman |

---

## 🚀 Getting Started

```bash
git clone https://github.com/merygon/Backend-App-Aesthetic.git
cd Backend-App-Aesthetic

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up database
python manage.py migrate

# Run server
python manage.py runserver
```

API available at `http://localhost:8000`

---

## 📋 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/users/register/` | Register new user |
| POST | `/api/users/login/` | Login |
| GET | `/api/auctions/` | List active auctions |
| POST | `/api/auctions/` | Create auction (with date validation) |
| POST | `/api/auctions/{id}/bid/` | Place a bid |
| GET/POST | `/api/ratings/` | Get or submit user ratings |

> Full collection in `DAS - Usuarios.postman_collection.json`

---

## 🗂️ Project Structure

```
aestheticProject/
├── users/          # User model, auth, registration
├── auctions/       # Auction model, bid logic, date validation
├── ratings/        # Rating model and endpoints
└── settings.py     # Django configuration
plantillas/         # HTML templates (if needed)
```

---

## 🔗 Related

- **Frontend** (Next.js): [Subastas-Aesthetic](https://github.com/merygon/Aesthetic-Auctions-Frontend)

---

## 👩‍💻 Authors

- María González Gómez · [GitHub](https://github.com/merygon)
- David Tarrasa Puebla · [GitHub](https://github.com/davidtarrasa)
