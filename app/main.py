from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.agent.brain import run_agent
from app.db import Order, SessionLocal, Ticket, init_db
from app.schemas.chat import ChatRequest, ChatResponse

app = FastAPI(title="JIGOS Core API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/tickets")
def list_tickets() -> list[dict]:
    db = SessionLocal()
    try:
        tickets = db.query(Ticket).order_by(Ticket.id.asc()).all()
        return [
            {
                "ticket_id": t.ticket_id,
                "customer_name": t.customer_name,
                "issue": t.issue,
                "priority": t.priority,
                "created_at": t.created_at.strftime("%d/%m/%Y %H:%M") if t.created_at else None,
            }
            for t in tickets
        ]
    finally:
        db.close()


@app.get("/orders")
def list_orders() -> list[dict]:
    db = SessionLocal()
    try:
        orders = db.query(Order).order_by(Order.order_id.asc()).all()
        return [
            {
                "order_id": o.order_id,
                "customer_name": o.customer_name,
                "status": o.status,
                "estimated_delivery": o.estimated_delivery,
            }
            for o in orders
        ]
    finally:
        db.close()


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    reply = run_agent(request.message)
    return ChatResponse(reply=reply)