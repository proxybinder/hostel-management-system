<h1 align="center"><b>Hostel Complaint Management System</b></h1>

<p align="justify">
  A web-based hostel management application built with Python, Django, and MySQL. Replaces manual paper-based workflows with a unified, role-aware web platform for students and administrators.
</p>

---

## **🧪 Features**

- **Role-Based Access Control** — Strict separation of privilege prevents students from accessing administrative features at both the API and UI layers.
- **JWT Authentication** — Stateless, scalable token-based login system using SimpleJWT for robust API security with automatic token refresh.
- **Dynamic Room Allocation** — Real-time occupancy tracking with automated room status updates on every allocation or vacate action.
- **Role-Aware Dashboards** — Context-sensitive interfaces that adapt dynamically based on the logged-in user's role without requiring page reloads.
- **Fee Management** — Admins create fee records; students pay pending/overdue fees in one click and download auto-generated PDF receipts.
- **Complaint Tracking** — Students submit maintenance complaints with category and priority; admins manage a full status workflow (Submitted → Assigned → In Progress → Resolved → Closed).
- **Visitor Logging** — Students register visitor requests; admins approve, reject, and record check-in/check-out timestamps.

---

## **💻 Tech Stack**
* **Backend:** Python, Django, Django REST Framework 
* **Authentication:** djangorestframework-simplejwt (JWT) 
* **Frontend:** HTML5, CSS3, Vanilla JavaScript 
* **Admin:** UI django-jazzmin 
* **Database:** MySQL 
* **PDF Generation:** ReportLab 

---

## **📁 Folder Structure**

```bash
hostel_project/
├── complaints/         # Complaint submission and status workflow
├── fees/               # Fee records, payment, and PDF receipt generation
├── hostel_mgmt/        # Django project settings and root URL config
├── rooms/              # Room inventory and student allocation management
├── static/             # Global CSS and JavaScript
│   ├── css/main.css
│   └── js/main.js
├── students/           # Custom User model, StudentProfile, JWT auth views
├── templates/
│   └── hostel/         # HTML page shells (base, dashboard, rooms, fees, etc.)
├── visitors/           # Visitor request registration and check-in/out
├── core_views.py       # Thin Django views that render HTML templates
├── manage.py
└── requirements.txt
```

---

## **🚀 Getting Started**

### 1. Clone the Repository

```bash
git clone https://github.com/proxybinder/hostel-management-system.git
cd hostel-complaint-management-system
```

### 2. Create and activate a virtual environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> **MySQL note:** Ensure MySQL is running and a database named `hostel_db` exists.  
> Update `NAME`, `USER`, and `PASSWORD` in `hostel_mgmt/settings.py` to match your local MySQL credentials before the next step.

### 4. Add a .env file to your root directory
This is the blueprint for .env file
```bash
  SECRET_KEY=your-actual-secret-key-goes-here (from hostel_mgmt/settings.py)
  DB_NAME=your_db_name
  DB_USER=your_db_user
  DB_PASSWORD=your_actual_db_password
  DB_HOST=localhost (default)
  DB_PORT=3306 (default)
```

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Create an administrator account

```bash
python manage.py createsuperuser
```

### 7. Run the development server

```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser.

---

## **📊 How it Works**

### Authentication flow
1. User submits email + password to `POST /api/auth/token/`.
2. The server validates credentials and returns a JWT access token + refresh token.
3. The frontend stores both tokens in `localStorage` and attaches the access token as a `Bearer` header on every subsequent API call.
4. When the access token expires, `main.js` silently calls `POST /api/auth/token/refresh/` and retries the original request.
5. On logout, `localStorage` is cleared and the user is redirected to `/login/`.

### Role-based access
- **Admin** — sees the Management sidebar section (Manage Rooms, Fee Records), can create/edit rooms and allocations, add fee records, manage complaints, and approve/reject visitors.
- **Student** — sees the Services sidebar section (My Fees, Complaints, Visitors), can pay their own fees, submit complaints, and register visitor requests. Management pages redirect back to `/dashboard/` automatically.

### Student auto-credentials
When an admin creates a new student account, the system auto-generates:
- **Student ID** — sequential number starting at `1000000001`
- **Roll Number** — sequential in the format `2HMS9001`, `2HMS9002`, …
- **Default password** — `FirstName@StudentID` (e.g. `Ravi@1000000001`)

### Fee payment flow
1. Admin creates a fee record for a student with an amount and due date.
2. The student sees the record on their dashboard and `/fees/` page with a **Pay now** button.
3. On payment, `POST /api/fees/{id}/pay/` marks the record as paid, records the date, and generates a receipt number (`REC-2026-0001`).
4. The student can then download a PDF receipt via `GET /api/fees/{id}/receipt/`.

## **📬 Contact**

For inquiries or contributions, reach out via 
GitHub: [proxybinder](https://github.com/proxybinder)