# django-orm-lab-week3-4

DTI412 Lab Assignment 3-4: Database Design, Django ORM, and Query Optimization.

A small **Training Management System** built with Django 5.x. It models departments,
employees, training courses and the training records that link employees to courses,
then practices QuerySet features (Q objects, F expressions, `select_related`,
`prefetch_related`).

## Project structure

```
django-orm-lab-week3-4/
├── manage.py
├── requirements.txt        # Django >=5.0,<6.0
├── seed_data.py            # Sample records for the database
├── part4_practice.py       # Part 4 query exercises
├── training_system/        # Project configuration package
└── core/                   # Application: models, admin
```

## Setup (Windows PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
```

On macOS / Linux use `source venv/bin/activate` instead of the Activate.ps1 line.

## Load sample data

```powershell
python manage.py shell < seed_data.py
```

## Run the admin site

```powershell
python manage.py runserver
```

Open http://127.0.0.1:8000/admin/ and log in with the superuser you created.

## Run the Part 4 queries

```powershell
python part4_practice.py
```

Run it once only: Task 4.2 raises IT salaries by 10 percent in the database.

## Models

| Model | Purpose |
|-------|---------|
| `Department` | A company department (1 to many employees) |
| `Employee` | A person who belongs to exactly one department |
| `Course` | A training course (many to many with employees) |
| `TrainingRecord` | Enrollment between an employee and a course (status, score) |

## Author

Kyaw Myat Thu (KyawMyatThu308)
