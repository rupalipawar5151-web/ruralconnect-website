# RuralConnect

**Village Grievance Submission & Resolution Tracker**

A GovTech web application that lets villagers file grievances online, automatically routes each complaint to the correct government department, tracks priority and resolution status, and gives officers a dashboard to manage and resolve tickets — backed by MongoDB and a Django REST Framework API.

---

## Features

- 📝 **Public grievance submission form** with real-time client-side validation
- 🏛️ **Automatic department routing** based on grievance category
- ⚡ **Priority detection** — urgent keywords in the description auto-escalate priority
- 🔍 **Public status tracker** — search by Ticket ID or mobile number
- 📊 **Officer dashboard** with live aggregation by category and status
- ✅ **One-click resolution** with automatic resolution-date logging
- 🔔 **Background notifications** simulated via Python threading
- 🌐 **REST API** (Django REST Framework) connecting the frontend to MongoDB

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript (vanilla, single-page app) |
| Backend | Python, Django |
| API | Django REST Framework |
| Database | MongoDB (Atlas) via PyMongo |

---

## Project Structure

```
Ruralconnect/
├── grievances/                  # Main Django app
│   ├── views.py                 # Page views
│   ├── api_views.py             # DRF API endpoints
│   ├── urls.py                  # App-level URL routing
│   ├── forms.py                 # Form + regex validation
│   ├── models.py                # Grievance, Officer, ResolutionTracker classes
│   ├── utils.py                 # Category-department dict, priority logic
│   ├── exceptions.py            # Custom exceptions (MissingCategoryError)
│   ├── notifications.py         # Threading-based notification service
│   ├── mongo_client.py          # MongoDB connection
│   └── mongo_crud.py            # CRUD + aggregation functions
│
├── ruralconnect/                # Project-level Django config
│   ├── settings.py
│   └── urls.py
│
├── templates/
│   └── grievances/
│       └── ruralconnect.html    # Main single-page frontend
│
├── static/
│   └── grievances/
│       ├── css/style.css
│       └── js/script.js         # Frontend logic, calls the DRF API
│
├── manage.py
└── requirements.txt
```

---

## Core Concepts Demonstrated

| Concept | Location |
|---|---|
| Dictionaries (category → department mapping) | `grievances/utils.py` |
| Lists (pending grievances) | `grievances/models.py` |
| Conditionals (priority routing) | `grievances/utils.py` |
| Functions & `datetime` module | `grievances/utils.py`, `grievances/models.py` |
| Custom exception handling | `grievances/exceptions.py` |
| Threading (notifications) | `grievances/notifications.py` |
| OOP — `Grievance`, `Officer`, `ResolutionTracker` classes | `grievances/models.py` |
| Regex validation (mobile, village name) | `grievances/forms.py` |
| MongoDB CRUD operations | `grievances/mongo_crud.py` |
| MongoDB aggregation (by category, by status) | `grievances/mongo_crud.py` |
| Django REST Framework API | `grievances/api_views.py` |

---

## Getting Started

### Prerequisites

- Python 3.11+
- A MongoDB Atlas account (or local MongoDB instance)

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/ruralconnect.git
cd ruralconnect
```

### 2. Create and activate a virtual environment

```bash
conda create -n ruralconnect python=3.11
conda activate ruralconnect
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MongoDB

Open `grievances/mongo_client.py` and set your own MongoDB connection string:

```python
MONGO_CONNECTION_STRING = "mongodb+srv://<username>:<password>@<cluster-address>/?appName=Cluster0"
```

> ⚠️ For production, move this into an environment variable instead of hardcoding it.

### 5. Run the development server

```bash
python manage.py runserver
```

### 6. Open the app

Visit **http://127.0.0.1:8000/** in your browser.

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/grievances/submit/` | Submit a new grievance |
| `GET` | `/api/grievances/` | List all grievances |
| `GET` | `/api/grievances/track/?ticket_id=...` | Track by ticket ID |
| `GET` | `/api/grievances/track/?mobile=...` | Track by mobile number |
| `POST` | `/api/grievances/<ticket_id>/resolve/` | Mark a grievance resolved |
| `GET` | `/api/grievances/aggregate/` | Get counts by category and status |

---


## License

This project was built as an academic/portfolio GovTech demo. Feel free to fork and adapt it.

---

## Author

Built by **Rupali Pawar** as a full-stack GovTech mini-project — Django + DRF + MongoDB backend connected to a custom HTML/CSS/JS frontend.
