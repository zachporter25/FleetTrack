# FleetTrack – Aircraft Maintenance Management System

## Overview

FleetTrack is a Python-based Aircraft Maintenance Management System developed using Flask. It provides a web-based dashboard for managing aircraft, tracking maintenance records, and managing staff.

The system is designed to organize aircraft fleet information, monitor maintenance activities, and support efficient fleet management.

## Features

### Dashboard
- View total aircraft.
- Monitor aircraft availability.
- Track aircraft currently in maintenance.
- View recent maintenance activity.

### Aircraft Management
- Register new aircraft.
- View aircraft fleet information.
- Archive aircraft.
- Restore archived aircraft.

### Maintenance Management
- Create maintenance records.
- Assign maintenance records to aircraft.
- Set estimated completion dates.
- Complete maintenance records.
- Search and sort maintenance history.
- Track maintenance authorization using Staff IDs.

### Staff Management
- Register staff members.
- Manage staff roles.
- Remove staff accounts.
- Role-based access control.

## User Roles

### Manager
- Full system access.
- Manage aircraft and staff.
- View archived aircraft.
- Access all maintenance information.

### Technician
- View aircraft and fleet information.
- Create and complete maintenance records.
- View and search maintenance history.

## Technologies Used

- Python
- Flask
- HTML
- CSS
- Bootstrap 5
- JSON for data storage

## Project Structure

```text
FleetTrack/
│
├── app.py
├── main.py
├── aircraft.py
├── fleet_manager.py
├── maintenance.py
├── staff.py
├── staff_manager.py
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── aircraft.html
│   ├── maintenance.html
│   ├── archived.html
│   └── staff.html
│
├── static/
│   └── css/
│       └── styles.css
│
└── data/
    ├── aircraft.json
    └── maintenance.json
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
```

### 2. Navigate to the Project Folder

```bash
cd FleetTrack
```

### 3. Install Dependencies

```bash
pip install flask
```

### 4. Run the Application

```bash
python app.py
```

### 5. Open in Your Browser

```text
http://127.0.0.1:5000
```

## Data Storage

FleetTrack uses JSON files to store aircraft and maintenance information. Staff account data is stored separately and should not be published in the repository.

## Demo Access

FleetTrack includes two demo accounts to demonstrate role-based access control.

| Role | Name | Username | Password |
|---|---|---|---|
| Manager | John Smith | jsmith | password123 |
| Technician | Jane Brown | jbrown | password456 |

### Manager Access
- Full system access.
- Manage aircraft and maintenance records.
- Register and manage staff.
- Archive and restore aircraft.

### Technician Access
- View aircraft and fleet information.
- Create and complete maintenance records.
- View and search maintenance history.
  
## Project Purpose

FleetTrack was developed to demonstrate object-oriented programming, Python application development, data persistence using JSON, web development with Flask, and role-based access control.
