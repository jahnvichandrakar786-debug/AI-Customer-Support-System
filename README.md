
# AI-Powered Customer Support & Ticket Management System

An AI-powered customer support system built using FastAPI, PostgreSQL and Ollama. It helps customers create and track support tickets while using a local AI model to generate support responses and classify tickets.

## Features

- User registration and login
- JWT-based authentication
- Password hashing
- Customer ticket creation and tracking
- Admin dashboard for managing tickets
- Ticket status management
- AI-generated customer support responses
- AI ticket category and priority classification
- Local LLM integration using Ollama

## Tech Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Pydantic
- JWT Authentication
- HTML, CSS, JavaScript
- Ollama
- Qwen 2.5 (1.5B)

## Project Structure

AI-Customer-Support/
├── app/
├── frontend/
├── .gitignore
├── requirements.txt
└── README.md


```

## Run Locally

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. pip install -r requirements.txt
4. Configure the `.env` file with database credentials and secret key.
5. Start PostgreSQL.
6.  download the qwen model:
ollama pull qwen2.5:1.5b.
7. Run the FastAPI backend:
```bash
python -m uvicorn app.main:app --reload
```

8. Open Swagger UI:

```text
http://127.0.0.1:8000/docs
```

9. Run the frontend using a local server.

## AI Integration

The project uses Ollama with the Qwen 2.5 1.5B model to generate customer support responses and classify tickets based on category and priority.

## Project Status

Core customer and admin workflows with local AI integration are implemented and tested.
