# seed_data.py
# Populates the database with sample records for the Training Management System.
# Run with:  python manage.py shell < seed_data.py
# Safe to run more than once: records are matched by their unique code.

from core.models import Department, Employee, Course, TrainingRecord

# Create Departments
hr, _ = Department.objects.get_or_create(code="HR", defaults={"name": "Human Resources"})
it, _ = Department.objects.get_or_create(code="IT", defaults={"name": "Information Technology"})
fin, _ = Department.objects.get_or_create(code="FIN", defaults={"name": "Finance"})

# Create Employees
e1, _ = Employee.objects.get_or_create(
    employee_code="EMP001",
    defaults=dict(first_name="John", last_name="Doe", email="john@example.com", salary=65000.00, department=it))
e2, _ = Employee.objects.get_or_create(
    employee_code="EMP002",
    defaults=dict(first_name="Jane", last_name="Smith", email="jane@example.com", salary=75000.00, department=it))
e3, _ = Employee.objects.get_or_create(
    employee_code="EMP003",
    defaults=dict(first_name="Alice", last_name="Johnson", email="alice@example.com", salary=55000.00, department=hr))
e4, _ = Employee.objects.get_or_create(
    employee_code="EMP004",
    defaults=dict(first_name="Bob", last_name="Brown", email="bob@example.com", salary=60000.00, department=fin))

# Create Courses
c1, _ = Course.objects.get_or_create(code="SEC101", defaults=dict(title="Cybersecurity Essentials", capacity=25))
c2, _ = Course.objects.get_or_create(code="DEV201", defaults=dict(title="Advanced Django ORM", capacity=30))

# Create Training Records
TrainingRecord.objects.get_or_create(
    employee=e1, course=c1, defaults=dict(completion_status="COMPLETED", score=88.50))
TrainingRecord.objects.get_or_create(
    employee=e1, course=c2, defaults=dict(completion_status="IN_PROGRESS"))
TrainingRecord.objects.get_or_create(
    employee=e2, course=c2, defaults=dict(completion_status="COMPLETED", score=95.00))
TrainingRecord.objects.get_or_create(
    employee=e3, course=c1, defaults=dict(completion_status="REGISTERED"))

print("Departments:", Department.objects.count())
print("Employees:", Employee.objects.count())
print("Courses:", Course.objects.count())
print("Training records:", TrainingRecord.objects.count())
