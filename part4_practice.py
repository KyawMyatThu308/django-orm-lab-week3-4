# part4_practice.py
# Part 4: QuerySet API, Advanced Logic, and Optimization
# Run from the project root (with the venv active):
#     python part4_practice.py
#
# NOTE: Task 4.2 raises IT salaries by 10 percent in the database.
# Run this script ONCE (running it again raises the salaries again).

import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "training_system.settings")
django.setup()

import django.db
from django.db.models import Q, F
from core.models import Employee, Course


def header(text):
    print()
    print("=" * 70)
    print(text)
    print("=" * 70)


# ---------------------------------------------------------------------
# Task 4.1: Complex Conditional Lookups with Q Objects
# ---------------------------------------------------------------------
header("Task 4.1: Q Objects")

# Query 1: employees in IT department OR earning > 70,000
query_or = Employee.objects.filter(
    Q(department__code="IT") | Q(salary__gt=70000)
)
print("OR Query Results:", list(query_or))
print("OR Query SQL:", query_or.query)

# Query 2: employees named "John" AND NOT in HR department
query_not = Employee.objects.filter(
    Q(first_name__icontains="John") & ~Q(department__code="HR")
)
print("AND NOT Query Results:", list(query_not))

# ---------------------------------------------------------------------
# Task 4.2: Database-Side Calculations with F Expressions
# ---------------------------------------------------------------------
header("Task 4.2: F Expressions (10% raise for IT)")

print("Before:")
for emp in Employee.objects.filter(department__code="IT"):
    print(f"  {emp.first_name} Salary: {emp.salary}")

# Atomic update directly inside the database engine
Employee.objects.filter(department__code="IT").update(salary=F("salary") * 1.10)

print("After:")
for emp in Employee.objects.filter(department__code="IT"):
    print(f"  {emp.first_name} New Salary: {emp.salary}")

# ---------------------------------------------------------------------
# Task 4.3: Diagnosing and Solving the N+1 Query Problem
# ---------------------------------------------------------------------
header("Task 4.3: N+1 Problem (unoptimized)")

django.db.reset_queries()
employees = Employee.objects.all()
for emp in employees:
    print(f"Employee: {emp.first_name}, Department: {emp.department.name}")

print(f"Total Queries Executed (Unoptimized): {len(django.db.connection.queries)}")

header("Solution 1: select_related() for Foreign Keys")

django.db.reset_queries()
optimized_employees = Employee.objects.select_related("department").all()
for emp in optimized_employees:
    print(f"Employee: {emp.first_name}, Department: {emp.department.name}")

print(f"Total Queries with select_related: {len(django.db.connection.queries)}")

header("Solution 2: prefetch_related() for Many-to-Many")

django.db.reset_queries()
courses = Course.objects.prefetch_related("attendees").all()
for course in courses:
    attendee_names = [emp.first_name for emp in course.attendees.all()]
    print(f"Course: {course.code}, Attendees: {', '.join(attendee_names)}")

print(f"Total Queries with prefetch_related: {len(django.db.connection.queries)}")
print()
