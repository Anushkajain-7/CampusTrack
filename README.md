# CampusTrack 🎓

**CampusTrack** is a fully containerized, robust, and modern web application designed for university students to track their placement and internship applications. It helps you manage opportunities, track interview stages, and view analytics on your progress.

## Features ✨
- **Full-Stack Architecture**: Server-rendered Flask frontend communicating seamlessly with a high-performance RESTful FastAPI backend.
- **Zero-Friction DB Setup**: PostgreSQL database automatically spins up, builds tables, and seeds initial data (`SEED_DEMO=true`) without any manual SQL commands.
- **Beautiful Dark Theme UI**: A custom, modern, sleek dark mode aesthetic with functional dashboards and timeline histories.
- **Analytics & Insights**: Chart.js integration to visualize stage distributions and application momentum.
- **Authentication**: JWT-based secure authentication with password hashing.

---

## Tech Stack 🛠️

* **Frontend**: Python, Flask, Jinja2 Templates, Vanilla CSS, Chart.js
* **Backend**: Python, FastAPI, SQLAlchemy ORM, Pydantic, Passlib (bcrypt)
* **Database**: PostgreSQL (pg_isready healthchecks)
* **Containerization**: Docker, Docker Compose

---

## How to Run locally 🚀

### Prerequisites
You only need **Docker** and **Docker Compose** installed on your machine. You do **not** need Python or PostgreSQL installed locally!

### 1. Boot the Application
Run this single command from the root directory:
```bash
docker compose up --build
```
*Note: This command will download the necessary Docker images, build the frontend/backend servers, start the Postgres database, migrate the schema automatically, and safely wait for Postgres readiness.*

### 2. Access the Applications
Once the terminal shows the services are running, open your browser:
- **Frontend Dashboard**: [http://localhost:5000](http://localhost:5000)
- **FastAPI Backend Swagger Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)

### 3. Login
Because `SEED_DEMO=true` is set in the `docker-compose.yml`, you can immediately log in with the test account (or register a new one):
- **Email**: `demo@campustrack.com`
- **Password**: `password123`

---

## API Documentation 📚
FastAPI automatically generates interactive API documentation. You can view, test, and interact with the REST API directly in your browser:
* **Interactive Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
* **ReDoc UI**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## Screenshots 📸
*(Placeholder for Project Screenshots)*

### Dashboard Overview
![Dashboard Placeholder](https://via.placeholder.com/1000x500.png?text=Dashboard+Overview)

### Application Timeline
![Timeline Placeholder](https://via.placeholder.com/1000x500.png?text=Application+Timeline)

### Opportunity Analytics
![Analytics Placeholder](https://via.placeholder.com/1000x500.png?text=Metrics+%2B+Charts)

---
*Built with ❤️ for hassle-free campus placement tracking.*
