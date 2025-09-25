# Alerting & Notification Platform

This project is a lightweight yet powerful alerting and notification system built with Django and Django REST Framework. It allows administrators to create and manage alerts with specific visibility rules, and ensures users receive persistent reminders until an alert is acknowledged or snoozed.

The design prioritizes clean architecture, extensibility, and adherence to Object-Oriented principles, featuring a refactored notification system based on the **Strategy Design Pattern**.

## Key Features

### Admin Features
- **Create & Manage Alerts**: Admins can create alerts with a title, message, severity, and delivery channel.
- **Granular Visibility Control**: Target alerts to the entire organization, specific teams, or individual users.
- **Extensible Notification Channels**: Choose between In-App and Email delivery for each alert, with a design that makes adding new channels (like SMS) trivial.
- **Analytics Dashboard**: A read-only API endpoint provides key metrics like total alerts created, read counts, snooze counts, and a breakdown by severity.

### End-User Features
- **Targeted Alerts**: Users only see alerts that are relevant to them.
- **Snooze Functionality**: Users can snooze an alert for the rest of the day to temporarily stop reminders.
- **Read/Unread Tracking**: Users can mark alerts as read to acknowledge them.

### System & Architectural Features
- **Recurring Reminders**: A background task (simulated via a management command) sends reminders every 2 hours for active, unread, and non-snoozed alerts.
- **Strategy Pattern**: The notification delivery logic is built using the Strategy design pattern, decoupling the reminder system from the delivery channels (`In-App`, `Email`). This makes the system highly extensible.
- **Single Page UI**: A simple HTML/JavaScript frontend is included for testing and demonstrating all backend functionalities.

## Tech Stack
- **Backend**: Python, Django, Django REST Framework
- **Database**: SQLite3 (for development)
- **Frontend**: Vanilla JavaScript, Tailwind CSS

## Setup and Installation
Follow these steps to get the project running locally.

```bash
git clone (https://github.com/Kathan99/alerting-system-assignment.git)
cd alerting-platform
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations notifications
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```
## API Access
The API will be available at `http://127.0.0.1:8000/api/`

## How to Use

### 1. Testing with the Frontend
After running the server, open the `index.html` file in your web browser.

- Use the **Admin Panel** to create alerts with different visibility rules
- Use the **User Alerts** panel to see alerts for the default user (`testuser1`) and interact with them (Read/Snooze)

### 2. Running the Reminder Logic
To simulate the sending of recurring reminders, run the following management command in your terminal:

```bash
python manage.py send_reminders
```

This command will find all eligible alerts and "send" notifications based on the delivery channel selected for each alert.

## API Endpoints

Admin Alerts: GET, POST /api/admin/alerts/
User Alerts: GET /api/alerts/
User Actions:

POST /api/alerts/{id}/mark_as_read/
POST /api/alerts/{id}/snooze/
Analytics: GET /api/analytics/
