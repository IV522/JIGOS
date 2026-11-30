import type { ChatRequest, ChatResponse, Order, Ticket } from "../types/ops";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

export async function sendChatMessage(message: string): Promise<ChatResponse> {
  const payload: ChatRequest = { message };

  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(`Error al enviar el mensaje (${response.status})`);
  }

  return (await response.json()) as ChatResponse;
}

export async function getTickets(): Promise<Ticket[]> {
  const response = await fetch(`${API_BASE_URL}/tickets`);

  if (!response.ok) {
    throw new Error(`Error al cargar los tickets (${response.status})`);
  }

  return (await response.json()) as Ticket[];
}

export async function getOrders(): Promise<Order[]> {
  const response = await fetch(`${API_BASE_URL}/orders`);

  if (!response.ok) {
    throw new Error(`Error al cargar los pedidos (${response.status})`);
  }

  return (await response.json()) as Order[];
}
