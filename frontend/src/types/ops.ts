export interface ChatRequest {
  message: string;
}

export interface ChatResponse {
  reply: string;
}

export interface Ticket {
  ticket_id: string;
  customer_name: string;
  issue: string;
  priority: "baja" | "media" | "alta" | string;
  created_at: string | null;
}

export interface Order {
  order_id: string;
  customer_name: string;
  status: string;
  estimated_delivery: string;
}
