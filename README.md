# Customer Churn Prediction AI System

A FastAPI-based system for predicting customer churn with AI insights, reporting, and email notifications.

## Features

- Customer churn prediction using ML models
- AI-powered insights generation
- Automated report generation
- Email notification system
- RESTful API with FastAPI
- Built with uv for dependency management

## Prerequisites

- Python 3.9 or higher
- uv package manager

## Installation

1. **Install uv** (if not installed):
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2, To install all the deps
```bash
    uv sync
```




# software requirements 
* Framework used:
    * Fastapi
    * Jinja Templateing engine.

# using fastapi we can build full levarage of background jobs and performance.

# using jinja we can run the UI.

# Run the following command to start the application
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

check after running the above command.
http://localhost:8000