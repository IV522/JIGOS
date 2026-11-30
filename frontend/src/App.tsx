import { Fragment, useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import { getOrders, getTickets, sendChatMessage } from "./api/opsApi";
import type { Order, Ticket } from "./types/ops";

interface ChatMessage {
  id: number;
  role: "user" | "assistant";
  content: string;
}

function FormattedText({ text }: { text: string }) {
  const lines = text.split("\n");
  return (
    <>
      {lines.map((line, lineIdx) => {
        const parts = line.split(/(\*\*.*?\*\*)/g);
        return (
          <Fragment key={lineIdx}>
            {parts.map((part, partIdx) => {
              if (part.startsWith("**") && part.endsWith("**")) {
                return <strong key={partIdx}>{part.slice(2, -2)}</strong>;
              }
              return <span key={partIdx}>{part}</span>;
            })}
            {lineIdx < lines.length - 1 && <br />}
          </Fragment>
        );
      })}
    </>
  );
}

export function App() {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: 1,
      role: "assistant",
      content:
        "Hola, soy tu asistente de operaciones. Puedes consultarme por el estado de un pedido o pedirme crear un ticket.",
    },
  ]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);

  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [loadingData, setLoadingData] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const chatEndRef = useRef<HTMLDivElement | null>(null);

  async function loadOperationalData() {
    setLoadingData(true);
    setError(null);
    try {
      const [ticketsData, ordersData] = await Promise.all([
        getTickets(),
        getOrders(),
      ]);
      setTickets(ticketsData);
      setOrders(ordersData);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "No se pudieron cargar los datos"
      );
    } finally {
      setLoadingData(false);
    }
  }

  useEffect(() => {
    void loadOperationalData();
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  async function submitPrompt(promptText: string) {
    const trimmed = promptText.trim();
    if (!trimmed || sending) return;

    const userMsg: ChatMessage = {
      id: Date.now(),
      role: "user",
      content: trimmed,
    };

    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setSending(true);
    setError(null);

    try {
      const res = await sendChatMessage(trimmed);
      const assistantMsg: ChatMessage = {
        id: Date.now() + 1,
        role: "assistant",
        content: res.reply,
      };
      setMessages((prev) => [...prev, assistantMsg]);
      await loadOperationalData();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Error al comunicarse con la API"
      );
    } finally {
      setSending(false);
    }
  }

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    void submitPrompt(input);
  }

  function getPriorityClass(priority: string) {
    const p = priority.toLowerCase();
    if (p === "alta") return "badge badge-alta";
    if (p === "media") return "badge badge-media";
    return "badge badge-baja";
  }

  return (
    <div className="app-container">
      <header className="app-header">
        <div>
          <h1 className="brand-title">
            <span className="status-dot" />
            JIGOS
          </h1>
          <p className="brand-subtitle">
            Panel operativo inteligente • FastAPI + SQLite + Groq
          </p>
        </div>
        <button
          type="button"
          className="btn-secondary"
          onClick={() => void loadOperationalData()}
          disabled={loadingData}
        >
          {loadingData ? "Actualizando..." : "↻ Refrescar datos"}
        </button>
      </header>

      {error && <div className="error-banner">{error}</div>}

      <div className="main-grid">
        <section className="card">
          <div className="card-header">
            <h2 className="card-title">Asistente de Operaciones</h2>
            <span className="count-pill">En línea</span>
          </div>

          <div className="chat-box">
            {messages.map((m) => (
              <div
                key={m.id}
                className={`msg-bubble ${
                  m.role === "user" ? "msg-user" : "msg-assistant"
                }`}
              >
                <span className="msg-role">
                  {m.role === "user" ? "Tú" : "JIGOS Agent"}
                </span>
                <FormattedText text={m.content} />
              </div>
            ))}
            {sending && (
              <div className="msg-bubble msg-assistant">
                <span className="msg-role">JIGOS Agent</span>
                <span style={{ opacity: 0.7 }}>Procesando solicitud...</span>
              </div>
            )}
            <div ref={chatEndRef} />
          </div>

          <div className="suggestions">
            <button
              type="button"
              className="chip"
              onClick={() => void submitPrompt("¿Cuál es el estado del pedido ORD-102?")}
              disabled={sending}
            >
              Consultar pedido ORD-102
            </button>
            <button
              type="button"
              className="chip"
              onClick={() =>
                void submitPrompt(
                  "Crea un ticket de prioridad media para Laura por factura pendiente"
                )
              }
              disabled={sending}
            >
              Crear ticket rápido
            </button>
          </div>

          <form onSubmit={handleSubmit} className="chat-form">
            <input
              type="text"
              className="chat-input"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Escribe una consulta o instrucción para el agente..."
              disabled={sending}
            />
            <button
              type="submit"
              className="btn-primary"
              disabled={sending || !input.trim()}
            >
              {sending ? "Enviando..." : "Enviar"}
            </button>
          </form>
        </section>

        <div className="side-stack">
          <section className="card">
            <div className="card-header">
              <h2 className="card-title">Tickets registrados</h2>
              <span className="count-pill">{tickets.length}</span>
            </div>

            {tickets.length === 0 ? (
              <p className="item-desc">No hay tickets registrados.</p>
            ) : (
              <ul className="item-list">
                {tickets.map((t) => (
                  <li key={t.ticket_id} className="item-card">
                    <div className="item-top">
                      <span className="item-id">
                        {t.ticket_id} • {t.customer_name}
                      </span>
                      <span className={getPriorityClass(t.priority)}>
                        {t.priority}
                      </span>
                    </div>
                    <p className="item-desc">{t.issue}</p>
                  </li>
                ))}
              </ul>
            )}
          </section>

          <section className="card">
            <div className="card-header">
              <h2 className="card-title">Pedidos activos</h2>
              <span className="count-pill">{orders.length}</span>
            </div>

            {orders.length === 0 ? (
              <p className="item-desc">No hay pedidos registrados.</p>
            ) : (
              <ul className="item-list">
                {orders.map((o) => (
                  <li key={o.order_id} className="item-card">
                    <div className="item-top">
                      <span className="item-id">
                        {o.order_id} • {o.customer_name}
                      </span>
                      <span className="badge badge-status">{o.status}</span>
                    </div>
                    <p className="item-desc">
                      Entrega estimada: {o.estimated_delivery}
                    </p>
                  </li>
                ))}
              </ul>
            )}
          </section>
        </div>
      </div>
    </div>
  );
}

export default App;
