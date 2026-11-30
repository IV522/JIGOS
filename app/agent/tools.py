from datetime import datetime
from app.db import Order, SessionLocal, Ticket


# --- 1. FUNCIONES REALES DE PYTHON (Conectadas a SQLite vía SQLAlchemy) ---
def check_order_status(order_id: str) -> dict:
    """Consulta el estado de un pedido por su código en la tabla orders."""
    db = SessionLocal()
    try:
        normalized_id = order_id.strip().upper()
        order = db.query(Order).filter(Order.order_id == normalized_id).first()
        if not order:
            return {"error": f"No se encontró el pedido {normalized_id}."}
        return {
            "order_id": order.order_id,
            "customer_name": order.customer_name,
            "status": order.status,
            "estimated_delivery": order.estimated_delivery,
        }
    finally:
        db.close()


def update_order_status(order_id: str, status: str) -> dict:
    """Actualiza el estado de un pedido existente en la tabla orders."""
    db = SessionLocal()
    try:
        normalized_id = order_id.strip().upper()
        order = db.query(Order).filter(Order.order_id == normalized_id).first()
        if not order:
            return {"error": f"No se encontró el pedido {normalized_id}."}

        clean_status = " ".join(status.strip().split())
        if not clean_status:
            return {"error": "El nuevo estado no puede estar vacío."}

        order.status = clean_status[0].upper() + clean_status[1:]
        db.commit()
        db.refresh(order)

        return {
            "order_id": order.order_id,
            "customer_name": order.customer_name,
            "status": order.status,
            "estimated_delivery": order.estimated_delivery,
        }
    finally:
        db.close()


def create_support_ticket(customer_name: str, issue: str, priority: str = "media") -> dict:
    """Crea un ticket de soporte técnico en la tabla tickets."""
    db = SessionLocal()
    try:
        next_number = db.query(Ticket).count() + 1001
        ticket_id = f"TCK-{next_number}"
        created_at = datetime.utcnow()

        new_ticket = Ticket(
            ticket_id=ticket_id,
            customer_name=customer_name.strip(),
            issue=issue.strip(),
            priority=priority.lower().strip(),
            created_at=created_at,
        )
        db.add(new_ticket)
        db.commit()
        db.refresh(new_ticket)

        return {
            "ticket_id": new_ticket.ticket_id,
            "customer_name": new_ticket.customer_name,
            "issue": new_ticket.issue,
            "priority": new_ticket.priority,
            "created_at": new_ticket.created_at.strftime("%d/%m/%Y"),
        }
    finally:
        db.close()


# --- 2. CATÁLOGO PARA EL LLM (Tool Schemas) ---
TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "check_order_status",
            "description": "Consulta el estado actual y fecha de entrega de un pedido usando su ID (ej. ORD-101).",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "El código identificador del pedido, por ejemplo ORD-101.",
                    }
                },
                "required": ["order_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_order_status",
            "description": "Actualiza el estado de un pedido existente (ej. 'En camino', 'Entregado', 'Retrasado en aduana', 'Cancelado').",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "El código identificador del pedido, por ejemplo ORD-102.",
                    },
                    "status": {
                        "type": "string",
                        "description": "El nuevo estado operativo del pedido.",
                    },
                },
                "required": ["order_id", "status"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_support_ticket",
            "description": "Crea un ticket de soporte cuando el usuario reporta un problema, queja o falla.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_name": {"type": "string", "description": "Nombre del cliente que reporta."},
                    "issue": {"type": "string", "description": "Descripción clara del problema."},
                    "priority": {
                        "type": "string",
                        "enum": ["baja", "media", "alta"],
                        "description": "Nivel de urgencia según la gravedad del problema.",
                    },
                },
                "required": ["customer_name", "issue"],
            },
        },
    },
]

# --- 3. MAPA DE EJECUCIÓN ---
AVAILABLE_TOOLS = {
    "check_order_status": check_order_status,
    "update_order_status": update_order_status,
    "create_support_ticket": create_support_ticket,
}
