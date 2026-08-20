# 🏥 DHIS — Digital Hospital Information System

> A full-stack Hospital Management System designed to digitally manage patients, doctors, nurses, appointments, admissions, laboratory services, pharmacy, billing and other hospital operations through one centralized platform.

---

## 🌐 Live Demo

🚀 **Live Application:**  
https://dhis-hospital-management-system-production.up.railway.app

💻 **GitHub Repository:**  
https://github.com/sansanju5413/DHIS-Hospital-Management-System

> ⚠️ The live application is currently hosted on a Railway trial environment. Availability may depend on the Railway trial status.

---

# 📌 About The Project

**DHIS (Digital Hospital Information System)** is a full-stack web-based Hospital Management System developed to bring different hospital departments and healthcare workflows together into a single digital platform.

The system is designed to connect:

- Patients
- Doctors
- Nurses
- Receptionists
- Laboratory staff
- Pharmacy staff
- Billing staff
- Radiology staff
- Administrators

DHIS provides role-based access so that each user can access the features and information relevant to their responsibilities.

The project focuses on improving hospital workflow, reducing manual work, organizing healthcare information and providing a centralized system for hospital operations.

---

# 🎯 Project Objectives

The main objectives of DHIS are:

- Digitize hospital management processes
- Centralize patient and hospital information
- Reduce manual paperwork
- Improve communication between hospital departments
- Provide secure authentication and authorization
- Implement role-based access control
- Manage appointments efficiently
- Manage patient admissions and discharges
- Manage doctors and nurses
- Manage medicines and prescriptions
- Manage laboratory tests
- Manage hospital billing
- Manage wards and beds
- Maintain patient medical information
- Provide dedicated dashboards for different hospital roles

---

# ✨ Key Features

## 👤 Patient Management

DHIS provides a dedicated patient portal with features such as:

- Patient registration
- Patient login
- Patient profile
- Patient dashboard
- Appointment information
- Medical information
- Prescriptions
- Vital signs
- Admission information
- Discharge information
- Patient-related healthcare records

---

## 👨‍⚕️ Doctor Management

Doctors can access their dedicated dashboard and manage their hospital activities.

Features include:

- Doctor dashboard
- Doctor profile
- Appointment management
- Doctor schedules
- Doctor holidays
- Patient information
- Prescriptions
- Medical records
- Nursing-related information where applicable

---

## 👩‍⚕️ Nurse Management

Nurses have a dedicated workflow for managing patient care.

Features include:

- Nurse dashboard
- Patient information
- Nursing notes
- Vital signs
- Medication administration
- Patient care information
- Shift handovers

---

## 📅 Appointment Management

The appointment module manages patient-doctor appointments.

Features include:

- Appointment scheduling
- Doctor availability
- Doctor schedules
- Doctor holidays
- Appointment status
- Patient appointment information
- Doctor appointment information

---

## 🏥 Admission Management

DHIS supports hospital admission workflows.

Features include:

- Patient admissions
- Admission requests
- Ward assignment
- Bed assignment
- Admission information
- Discharge management

---

## 🛏️ Ward & Bed Management

The system provides hospital infrastructure management.

Features include:

- Ward management
- Bed management
- Bed availability
- Patient bed assignment
- Ward-related information

---

## 💊 Pharmacy & Medicine Management

The pharmacy module manages medicines and prescriptions.

Features include:

- Medicine management
- Prescription management
- Medication administration
- Medicine information
- Patient medication records

---

## 🧪 Laboratory Management

The laboratory module supports hospital diagnostic workflows.

Features include:

- Laboratory test management
- Test requests
- Test information
- Test results
- Patient laboratory records

---

## 💳 Billing Management

The billing module manages hospital financial information.

Features include:

- Hospital charges
- Bills
- Patient billing information
- Billing records
- Charge management

---

## 🩺 Vital Signs

DHIS maintains patient vital information.

Examples include:

- Blood pressure
- Heart rate
- Temperature
- Oxygen saturation
- Other patient vital information

---

## 📝 Nursing Notes

Nurses can maintain digital nursing notes related to patient care.

This helps hospital staff maintain organized patient-care information.

---

## 🔄 Shift Handover

The system includes shift handover management for hospital staff.

This allows important information to be recorded and transferred between staff shifts.

---

# 🔐 Authentication & Authorization

DHIS implements authentication and role-based authorization.

Users must authenticate before accessing protected areas of the system.

The system supports:

- Patient login
- Patient registration
- Staff login
- Password verification
- Password hashing
- Session management
- Role-based access
- Account status checking
- Dashboard redirection based on role

---

# 👥 User Roles

The system contains different hospital roles.

### 🛡️ Admin

Responsible for overall hospital system management.

### 👨‍⚕️ Doctor

Responsible for patient care, appointments and medical information.

### 👩‍⚕️ Nurse

Responsible for nursing activities and patient-care information.

### 🧑‍💼 Receptionist

Responsible for patient and appointment-related administrative operations.

### 🧪 Laboratory Staff

Responsible for laboratory tests and results.

### 💊 Pharmacy Staff

Responsible for medicines and pharmacy operations.

### 💳 Billing Staff

Responsible for hospital billing and charges.

### 🩻 Radiology Staff

Responsible for radiology-related hospital operations.

### 👤 Patient

Responsible for accessing their own healthcare information and patient services.

---

# 🔄 Authentication Flow
'
                    ┌─────────────────┐
                    │      LOGIN      │
                    └────────┬────────┘
                             │
                             ▼
                  ┌─────────────────────┐
                  │ Verify Credentials  │
                  └──────────┬──────────┘
                             │
                             ▼
                     ┌───────────────┐
                     │  Check Role   │
                     └───────┬───────┘
                             │
          ┌──────────────────┼──────────────────┐
          │                  │                  │
          ▼                  ▼                  ▼
       Patient             Staff              Admin
          │                  │                  │
          ▼                  ▼                  ▼
   Patient Portal      Role Dashboard     Admin Dashboard


System Architecture
'
                    ┌──────────────────────┐
                    │      Web Browser     │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │     Flask Backend    │
                    └──────────┬───────────┘
                               │
                ┌──────────────┼──────────────┐
                │              │              │
                ▼              ▼              ▼
          Authentication     Routes        Business Logic
                │              │              │
                └──────────────┼──────────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │     SQLAlchemy ORM   │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │     MySQL / MariaDB  │
                    └──────────────────────┘

# 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend Programming |
| Flask | Web Application Framework |
| SQLAlchemy | ORM and Database Interaction |
| MySQL / MariaDB | Relational Database |
| PyMySQL | Python Database Driver |
| Flask-Bcrypt | Password Hashing |
| Jinja2 | Server-Side Templating |
| HTML5 | Webpage Structure |
| CSS3 | User Interface Styling |
| JavaScript | Client-Side Interactions |
| Git | Version Control |
| GitHub | Source Code Management |
| Railway | Application Deployment |
| phpMyAdmin | Database Management |

---

# 🗄️ Database

DHIS uses a relational database architecture.

The `dhis_db` database contains the following major tables:

```text
admission_requests
admissions
appointments
beds
bills
charges
discharges
doctor_holidays
doctor_schedules
doctors
laboratory_tests
medication_administrations
medicine
nurses
nursing_notes
patients
prescriptions
roles
shift_handovers
staff
users
vital_signs
wards

🔗 Database Relationships
The application uses SQLAlchemy models to represent relationships between hospital entities.
Users
 │
 ├── Roles
 ├── Patients
 ├── Doctors
 ├── Nurses
 └── Staff

Patients
 │
 ├── Appointments
 ├── Admissions
 ├── Discharges
 ├── Prescriptions
 ├── Laboratory Tests
 ├── Vital Signs
 ├── Nursing Notes
 └── Bills

Doctors
 │
 ├── Appointments
 ├── Doctor Schedules
 ├── Doctor Holidays
 └── Prescriptions

Admissions
 │
 ├── Wards
 └── Beds

📂 Project Structure

DHIS/
│
├── app/
│   │
│   ├── models/
│   │   ├── admission.py
│   │   ├── admission_request.py
│   │   ├── appointment.py
│   │   ├── bed.py
│   │   ├── bill.py
│   │   ├── charge.py
│   │   ├── discharge.py
│   │   ├── doctor.py
│   │   ├── doctor_holiday.py
│   │   ├── doctor_schedule.py
│   │   ├── laboratory_test.py
│   │   ├── medication_administration.py
│   │   ├── medicine.py
│   │   ├── nurse.py
│   │   ├── nursing_note.py
│   │   ├── patient.py
│   │   ├── prescription.py
│   │   ├── role.py
│   │   ├── shift_handover.py
│   │   ├── staff.py
│   │   ├── user.py
│   │   ├── vital_sign.py
│   │   └── ward.py
│   │
│   ├── routes/
│   │   ├── auth.py
│   │   ├── main.py
│   │   ├── dashboard.py
│   │   ├── patient.py
│   │   ├── doctor.py
│   │   ├── nurse.py
│   │   ├── receptionist.py
│   │   ├── laboratory.py
│   │   ├── pharmacy.py
│   │   ├── billing.py
│   │   ├── radiology.py
│   │   └── ...
│   │
│   ├── templates/
│   │   ├── auth/
│   │   ├── patient/
│   │   ├── doctor/
│   │   ├── nurse/
│   │   ├── receptionist/
│   │   ├── laboratory/
│   │   ├── pharmacy/
│   │   ├── billing/
│   │   ├── radiology/
│   │   ├── dashboard/
│   │   └── home.html
│   │
│   ├── static/
│   │   └── css/
│   │
│   ├── database.py
│   └── __init__.py
│
├── config.py
├── app.py
├── requirements.txt
├── .env
└── README.md

🚀 Installation & Setup
1. Clone the Repository
git clone https://github.com/sansanju5413/DHIS-Hospital-Management-System.git

Move into the project directory:
cd DHIS-Hospital-Management-System

🐍 2. Create Virtual Environment
python -m venv venv
Activate the virtual environment on Windows:
venv\Scripts\activate

📦 3. Install Dependencies
pip install -r requirements.txt

🗄️ 4. Create Database
Create a database named:
CREATE DATABASE dhis_db;
If you are using phpMyAdmin:
Open phpMyAdmin.
Click New.
Enter:
dhis_db
Click Create.

⚙️ 5. Configure Environment Variables
Create a .env file in the project root.
Example:
SECRET_KEY=your_secret_key

DB_HOST=localhost
DB_PORT=3306
DB_NAME=dhis_db
DB_USER=root
DB_PASSWORD=your_database_password
⚠️ Never upload your .env file or database password to GitHub.
Add the following to .gitignore:
.env
venv/
__pycache__/
*.pyc
▶️ 6. Run the Application
Activate the virtual environment and run:
python app.py
The application should start at:
http://127.0.0.1:5000
Open the URL in your browser.
☁️ Deployment
The DHIS project is deployed using Railway.
Deployment workflow:
Local Development
       │
       ▼
   Git Commit
       │
       ▼
     GitHub
       │
       ▼
    Railway
       │
       ▼
 Production Server
       │
       ▼
   Live Website
The GitHub repository is connected to Railway, allowing changes pushed to the repository to trigger a new deployment.

🔄 Development Workflow
Write Code
    ↓
Test Locally
    ↓
Check Database
    ↓
git status
    ↓
git add .
    ↓
git commit
    ↓
git push
    ↓
GitHub
    ↓
Railway Deployment
Example:
git status
git add .
git commit -m "Update DHIS homepage"
git push origin main
🔐 Security
DHIS includes several security-oriented features:
Password hashing
Environment variables for database credentials
Session-based authentication
Role-based authorization
Protected routes
Account status validation
Separation of application configuration
.env exclusion from Git
For real-world production deployment, additional security, privacy and compliance measures would be required.

📊 Hospital Workflow
A simplified DHIS hospital workflow:
Patient
   │
   ▼
Registration
   │
   ▼
Appointment
   │
   ▼
Doctor Consultation
   │
   ├───────────────┐
   │               │
   ▼               ▼
Laboratory      Prescription
   │               │
   ▼               ▼
Test Result     Pharmacy
   │               │
   └───────┬───────┘
           │
           ▼
       Treatment
           │
           ▼
       Admission
           │
           ▼
        Billing
           │
           ▼
       Discharge

🧑‍💻 Development
This project demonstrates practical full-stack web development using:
Backend
Python
Flask
Flask Blueprints
Flask Application Factory
SQLAlchemy ORM
Authentication
Authorization
Session Management
Password Hashing
Business Logic
Database
MySQL / MariaDB
SQL
SQLAlchemy
Relational Database Design
Primary Keys
Foreign Keys
Database Relationships
CRUD Operations
Frontend
HTML5
CSS3
JavaScript
Jinja2 Templates
Responsive User Interfaces
Forms
Dashboards
Development & Deployment
VS Code
Git
GitHub
phpMyAdmin
MySQL / MariaDB
Railway


📚 What This Project Demonstrates
DHIS demonstrates practical knowledge of:
Full-stack web application development
Flask backend development
Database-driven application development
MVC-style application organization
Authentication and authorization
Role-based access control
CRUD operations
Relational database design
SQLAlchemy ORM
Hospital workflow management
Frontend development
Git and GitHub
Cloud deployment

🚀 Future Enhancements
Possible future improvements include:
📱 Mobile application
📊 Advanced analytics dashboards
📧 Email notifications
🔔 Real-time notifications
📄 PDF medical reports
💳 Online payment gateway
🤖 AI-assisted healthcare features
🩺 Telemedicine
📈 Hospital performance analytics
🔐 Two-factor authentication
🗃️ Advanced audit logging
☁️ Production-grade cloud database
🔄 Automated database backups
⚠️ Disclaimer
DHIS is an educational/software development project created to demonstrate hospital management workflows.
It should not be considered a certified medical information system or used for real-world clinical decision-making without appropriate security, privacy, compliance, validation and regulatory requirements.




👨‍💻 Developer
Sanju H S
Bachelor of Engineering in Artificial
Intelligence & Machine Learning.

Areas of Interest
Full-Stack Web Development
Python
Flask
Django 
SQL
Database Development
Data Analytics
Artificial Intelligence & Machine Learning

🔗 Project Links
🌐 Live Demo
https://dhis-hospital-management-system-production.up.railway.app⁠�

💻 GitHub Repository
https://github.com/sansanju5413/DHIS-Hospital-Management-System⁠�

⭐ Support
If you find this project useful or interesting, consider giving the repository a ⭐ on GitHub.

🏥 DHIS
Digital Hospital Information System
Connecting Patients. Empowering Healthcare. Digitizing Hospitals.
