# EduCore - Student & Course Management System

**Project Status:** Active Development — Shayan Arif

A multi-module web application built with **FastAPI**, **SQLAlchemy (SQLite)**, **Jinja2**, **Tailwind CSS**, and **Chart.js**, deployed to **Microsoft Azure App Service** via **Jenkins** and **GitHub Actions** CI/CD pipelines.

## Features
- **Analytics Dashboard:** Live KPIs (students, courses, enrollments, average GPA) and Chart.js visualizations.
- **Student Management:** Add, search, and delete student records.
- **Course Catalog:** Create and view courses with credit hours and instructors.
- **Enrollments & Grading:** Enroll students in courses, assign letter grades (A–F), and auto-calculate GPA.
- **REST API & Health Check:** `/health`, `/api/students`, and Swagger docs at `/docs`.

## Run Locally
```bash
pip install -r requirements.txt
python -m pytest -v
python -m uvicorn app.main:app --reload