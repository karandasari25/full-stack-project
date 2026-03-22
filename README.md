# CrowdSolve — Community Problem Solving Platform

CrowdSolve is a web-based platform that allows citizens to report and track community issues such as road damage, water supply problems, electricity failures, garbage collection issues, or other local infrastructure concerns. 

The system enables users to submit complaints, upload details about the problem, and allow other citizens to vote for the issues they believe should be prioritized. The more votes an issue receives, the higher its priority becomes.

Government officials or administrators can access a dedicated dashboard where they can monitor reported issues, update their status, and mark them as resolved once the problem has been addressed.

## Features
- **Citizen Accounts**: Secure registration and login.
- **Issue Reporting**: Submit reports with categories, locations, descriptions, and optional image uploads.
- **Voting System**: Upvote pressing issues dynamically to increase their priority without page reloads.
- **Interactive Feed**: Search, filter, and sort all reported community problems.
- **Admin Dashboard**: View platform analytics, manage all reports, and update issue statuses (Pending, In Progress, Resolved).
- **Responsive Aesthetics**: Powered by Bootstrap 5 and custom CSS for a modern, glassmorphic UI.

## Technology Stack
- **Backend**: Python Flask
- **Database**: SQLite
- **Frontend**: HTML5, Bootstrap 5, Custom CSS
- **Interactivity**: JavaScript, jQuery (AJAX voting, Form validation)

## Installation Instructions

1. **Clone the Repository**
   ```bash
   git clone <your-repo-url>
   cd crowdsolve
   ```

2. **Set up a Virtual Environment (Optional but recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize Database**
   This creates the required `database.db` SQLite file with schemas.
   ```bash
   python init_db.py
   ```

5. **Run the Application**
   ```bash
   python app.py
   ```

6. **Access the Site**
   Open your browser and navigate to `http://127.0.0.1:5000`

## How to Test the Admin Dashboard
To test admin controls, register a new account and include the word **"admin"** anywhere in your email address (e.g., `cityadmin@example.com`). The system will automatically assign you the `admin` role, allowing you to access the `/admin` dashboard and update issue statuses.

---
*Built to empower communities and improve local infrastructure resolution times.*
