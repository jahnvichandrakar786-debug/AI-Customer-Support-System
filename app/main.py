from fastapi.middleware.cors import CORSMiddleware
import httpx
import  json

from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.exc import IntegrityError

from app.database import engine, Base, SessionLocal
from app import models
from app.schemas import UserCreate, TicketCreate
from app.security import hash_password, verify_password
from app.models import User, Ticket
from app.auth import create_access_token, get_current_user

def get_current_agent(
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ["admin", "agent"]:
        raise HTTPException(
            status_code=403,
            detail="Access denied. Agent or admin only."
        )

    return current_user
app = FastAPI(
    title="AI Customer Support System",
    description="AI-powered customer support backend",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)


@app.get("/")
def home():
    return {
        "message": "AI Customer Support Backend is running!"
    }


# USER REGISTRATION
@app.post("/register")
def register_user(user: UserCreate):

    db = SessionLocal()

    try:
        hashed_password = hash_password(user.password)

        new_user = User(
            name=user.name,
            email=user.email,
            password=hashed_password
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return {
            "message": "User registered successfully!",
            "user_id": new_user.id
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    finally:
        db.close()


# USER LOGIN
@app.post("/login")
def login_user(email: str, password: str):

    db = SessionLocal()

    try:
        user = db.query(User).filter(
            User.email == email
        ).first()

        if not user:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        if not verify_password(password, user.password):
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        access_token = create_access_token({
            "sub": str(user.id),
            "role": user.role
        })

        return {
            "access_token": access_token,
            "token_type": "bearer"
        }

    finally:
        db.close()


# USER PROFILE
@app.get("/profile")
def get_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "role": current_user.role
    }


# CREATE TICKET
@app.post("/tickets")
def create_ticket(
    ticket: TicketCreate,
    current_user: User = Depends(get_current_user)
):

    db = SessionLocal()

    try:
        new_ticket = Ticket(
            title=ticket.title,
            description=ticket.description,
            user_id=current_user.id
        )

        db.add(new_ticket)
        db.commit()
        db.refresh(new_ticket)

        return {
            "message": "Ticket created successfully!",
            "ticket_id": new_ticket.id,
            "title": new_ticket.title,
            "status": new_ticket.status
        }

    finally:
        db.close()


# GET USER TICKETS
@app.get("/tickets")
def get_tickets(
    current_user: User = Depends(get_current_user)
):

    db = SessionLocal()

    try:
        tickets = db.query(Ticket).filter(
            Ticket.user_id == current_user.id
        ).all()

        return tickets

    finally:
        db.close()


# UPDATE TICKET STATUS
@app.patch("/tickets/{ticket_id}")
def update_ticket(
    ticket_id: int,
    status: str,
    current_user: User = Depends(get_current_user)
):

    db = SessionLocal()

    try:
        ticket = db.query(Ticket).filter(
            Ticket.id == ticket_id,
            Ticket.user_id == current_user.id
        ).first()

        if ticket is None:
            raise HTTPException(
                status_code=404,
                detail="Ticket not found"
            )

        if status not in ["open", "in_progress", "closed"]:
            raise HTTPException(
                status_code=400,
                detail="Invalid ticket status"
            )

        ticket.status = status
        db.commit()
        db.refresh(ticket)

        return {
            "message": "Ticket status updated!",
            "ticket_id": ticket.id,
            "status": ticket.status
        }

    finally:
        db.close()


# AI CHAT USING LOCAL OLLAMA MODEL
@app.post("/ai/chat")
async def ai_chat(message: str):

    async with httpx.AsyncClient() as client:

        response = await client.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "qwen2.5:1.5b",
                "messages": [
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                "stream": False
            },
            timeout=120.0
        )

        response.raise_for_status()

    result = response.json()

    return {
        "user_message": message,
        "ai_response": result["message"]["content"]
    }

# AI RESPONSE FOR SUPPORT TICKET

@app.post("/tickets/{ticket_id}/ai-response")
async def generate_ticket_response(
    ticket_id: int,
    current_user: User = Depends(get_current_user)
):
    db = SessionLocal()

    try:
        ticket = db.query(Ticket).filter(
            Ticket.id == ticket_id,
            Ticket.user_id == current_user.id
        ).first()

        if ticket is None:
            raise HTTPException(
                status_code=404,
                detail="Ticket not found"
            )

        prompt = f"""
        You are a professional customer support assistant.

        A customer has submitted this support ticket.

        Title: {ticket.title}
        Description: {ticket.description}

        Understand the customer's problem and provide:
        1. A polite greeting.
        2. An explanation of the possible solution.
        3. Clear step-by-step troubleshooting instructions.
        4. A polite closing message.

        Do not claim that you have fixed the issue.
        """

        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://localhost:11434/api/chat",
                json={
                    "model": "qwen2.5:1.5b",
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "stream": False
                },
                timeout=120.0
            )

            response.raise_for_status()

        result = response.json()

        return {
            "ticket_id": ticket.id,
            "ticket_title": ticket.title,
            "ai_response": result["message"]["content"]
        }

    finally:
        db.close()

# AI TICKET CLASSIFICATION AND PRIORITY

@app.post("/tickets/{ticket_id}/classify")
async def classify_ticket(
    ticket_id: int,
    current_user: User = Depends(get_current_user)
):
    db = SessionLocal()

    try:
        ticket = db.query(Ticket).filter(
            Ticket.id == ticket_id,
            Ticket.user_id == current_user.id
        ).first()

        if ticket is None:
            raise HTTPException(
                status_code=404,
                detail="Ticket not found"
            )

        prompt = f"""
        Analyze this customer support ticket.

        Title: {ticket.title}
        Description: {ticket.description}

        Return ONLY valid JSON in this format:
        {{
            "category": "Login Issue",
            "priority": "High"
        }}

        Category must be one of:
        Login Issue, Payment Issue, Technical Issue, Account Issue, Other.

        Priority must be one of:
        Low, Medium, High.
        """

        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://localhost:11434/api/chat",
                json={
                    "model": "qwen2.5:1.5b",
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "stream": False,
                    "format": "json"
                },
                timeout=120.0
            )

            response.raise_for_status()

        result = response.json()
        classification = json.loads(
            result["message"]["content"]
        )

        return {
            "ticket_id": ticket.id,
            "ticket_title": ticket.title,
            "category": classification["category"],
            "priority": classification["priority"]
        }

    except (ValueError, KeyError):
        raise HTTPException(
            status_code=502,
            detail="AI returned an invalid classification"
        )

    finally:
        db.close()


# VIEW ALL TICKETS - ADMIN / AGENT

@app.get("/admin/tickets")
def get_all_tickets(
    current_agent: User = Depends(get_current_agent)
):
    db = SessionLocal()

    try:
        tickets = db.query(Ticket).all()

        return tickets

    finally:
        db.close()        

# UPDATE TICKET STATUS - ADMIN / AGENT

@app.patch("/admin/tickets/{ticket_id}")
def admin_update_ticket(
    ticket_id: int,
    status: str,
    current_agent: User = Depends(get_current_agent)
):
    db = SessionLocal()

    try:
        ticket = db.query(Ticket).filter(
            Ticket.id == ticket_id
        ).first()

        if ticket is None:
            raise HTTPException(
                status_code=404,
                detail="Ticket not found"
            )

        if status not in ["open", "in_progress", "closed"]:
            raise HTTPException(
                status_code=400,
                detail="Invalid ticket status"
            )

        ticket.status = status
        db.commit()
        db.refresh(ticket)

        return {
            "message": "Ticket status updated successfully!",
            "ticket_id": ticket.id,
            "status": ticket.status
        }

    finally:
        db.close()        