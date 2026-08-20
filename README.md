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
