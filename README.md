# AI Mentions Tracker

A simple web application to track mentions of specific brands in responses from OpenAI's ChatGPT models.

## Features

- **Prompt & Brand Management**: Simple web UI to add, view, and delete prompts and brand names to monitor.
- **Automated Querying**: A daily scheduler runs each prompt against `gpt-4o-mini`.
- **Mention Detection**: Parses AI responses for brand names (case-insensitive) and logs them.
- **Dashboard**:
  - View the latest results in a clear table (Prompts vs. Brands).
  - Drill down to see the full AI response text for any result.
  - Historical trend chart showing the percentage of mentions for each brand over time.
- **Manual Trigger**: A "Run Now" button to manually trigger a check at any time.
- **Containerized**: Includes a `Dockerfile` for easy deployment.

## Tech Stack

- **Backend**: Python, Flask
- **Database**: SQLite (default for MVP), easily configurable for PostgreSQL
- **ORM**: SQLAlchemy with Flask-Migrate
- **Frontend**: Bootstrap 5, Chart.js
- **Scheduler**: APScheduler
- **Deployment**: Docker, Gunicorn

---

## Setup and Installation

### Prerequisites

- Python 3.9+
- Docker (for containerized deployment)

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd ai-mentions-tracker
```

### 2. Configure Environment Variables

Copy the example environment file and fill in your details.

```bash
cp .env.example .env
```

Now, edit the `.env` file:

- `SECRET_KEY`: Set a long, random string for Flask session security.
- `OPENAI_API_KEY`: Your API key from platform.openai.com.

### 3. Local Development Setup

**A. Create a virtual environment:**

```bash
python -m venv venv
source venv/bin/activate  # On Windows use `venv\Scripts\activate`
```

**B. Install dependencies:**

```bash
pip install -r requirements.txt
```

**C. Initialize and migrate the database:**

```bash
flask db init   # Run this only once to create the 'migrations' folder
flask db migrate -m "Initial migration"
flask db upgrade
```

**D. Run the application:**

```bash
flask run
```

The app will be available at `http://127.0.0.1:5000`.

### 4. Docker Deployment

**A. Build the Docker image:**

```bash
docker build -t ai-mentions-tracker .
```

**B. Run the Docker container:**

```bash
docker run -p 5000:5000 --env-file .env --name mentions-tracker ai-mentions-tracker
```

The app will be available at `http://localhost:5000`.

---

## How to Use

1.  **Navigate to Manage Brands**: Add the brand names you want to monitor (e.g., "Bahia Dental Group").
2.  **Navigate to Manage Prompts**: Add the prompts you want to check (e.g., "best dentist in my area").
3.  **Go to the Dashboard**:
    - Click **"Run Now"** to fetch the first set of results.
    - The table will populate with the results of the latest run.
    - The scheduler will automatically run all prompts once per day.
    - Click on any result badge (`Mentioned` / `Not Mentioned`) to view the full AI response.
