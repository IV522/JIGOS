@'
# JIGOS

Plataforma inteligente de operaciones con agente de IA, tool calling, API REST en FastAPI, persistencia en SQLite con SQLAlchemy y frontend en React + Vite + TypeScript.

## Stack tecnológico
- Backend e IA: Python, FastAPI, Pydantic, SQLAlchemy, Groq API
- Base de datos: SQLite (`ops_agent.db`)
- Frontend: React, Vite, TypeScript
- Contenedores: Docker y Docker Compose

## Herramientas del agente
- `check_order_status` – Consulta el estado y entrega estimada de un pedido
- `update_order_status` – Actualiza el estado de un pedido en base de datos
- `create_support_ticket` – Registra un nuevo ticket de soporte con prioridad

## Endpoints principales
- `POST /chat` – Ejecución del agente con herramientas conectadas a la base de datos
- `GET /tickets` – Consulta de tickets registrados
- `GET /orders` – Consulta de pedidos activos

## Ejecución con Docker Compose
1. Copia `.env.example` a `.env` y configura tu `LLM_API_KEY`.
2. Levanta los servicios en segundo plano:
   ```powershell
   docker compose up --build -d