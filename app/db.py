from datetime import datetime
import os
from pathlib import Path
from sqlalchemy import Column, DateTime, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./ops_agent.db")

if DATABASE_URL.startswith("sqlite:///"):
    db_file = DATABASE_URL.removeprefix("sqlite:///")
    if db_file and db_file != ":memory:":
        Path(db_file).parent.mkdir(parents=True, exist_ok=True)

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Order(Base):
    __tablename__ = "orders"

    order_id = Column(String, primary_key=True, index=True)
    customer_name = Column(String, nullable=False)
    status = Column(String, nullable=False)
    estimated_delivery = Column(String, nullable=False)


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(String, unique=True, index=True, nullable=False)
    customer_name = Column(String, nullable=False)
    issue = Column(String, nullable=False)
    priority = Column(String, nullable=False, default="media")
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        if db.query(Order).count() == 0:
            db.add_all([
                Order(
                    order_id="ORD-101",
                    customer_name="Carlos Ruiz",
                    status="En camino",
                    estimated_delivery="2026-11-20",
                ),
                Order(
                    order_id="ORD-102",
                    customer_name="Laura Gómez",
                    status="Retrasado en aduana",
                    estimated_delivery="2026-11-23",
                ),
            ])
            db.commit()
    finally:
        db.close()