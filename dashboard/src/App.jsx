// dashboard/src/App.jsx
import { useState, useEffect, useRef } from "react"

const API = "http://localhost:8000"
const WS  = "ws://localhost:8000/ws/logs"

export default function App() {
  const [stats, setStats]   = useState({ total: 0, enviadas: 0, skip_match: 0, errores: 0 })
  const [apps, setApps]     = useState([])
  const [logs, setLogs]     = useState([])
  const [botActivo, setBotActivo] = useState(false)
  const logsRef = useRef(null)
  const wsRef   = useRef(null)

  // Cargar datos al iniciar
  useEffect(() => {
    fetchDatos()
    const intervalo = setInterval(fetchDatos, 5000) // refresca cada 5s
    return () => clearInterval(intervalo)
  }, [])

  // Auto-scroll en logs
  useEffect(() => {
    if (logsRef.current) {
      logsRef.current.scrollTop = logsRef.current.scrollHeight
    }
  }, [logs])

  async function fetchDatos() {
    const [s, a] = await Promise.all([
      fetch(`${API}/stats`).then(r => r.json()),
      fetch(`${API}/aplicaciones`).then(r => r.json()),
    ])
    setStats(s)
    setApps(a.slice(-50).reverse()) // últimas 50
  }

  async function iniciarBot() {
    setBotActivo(true)
    setLogs([])

    // Conectar WebSocket para logs
    wsRef.current = new WebSocket(WS)
    wsRef.current.onmessage = (e) => {
      setLogs(prev => [...prev, e.data])
    }
    wsRef.current.onclose = () => setBotActivo(false)

    await fetch(`${API}/bot/iniciar`, { method: "POST" })
  }

  const colorEstado = {
    enviada:    "#22c55e",
    skip_match: "#f59e0b",
    error:      "#ef4444",
  }

  return (
    <div style={{ fontFamily: "sans-serif", padding: "2rem", maxWidth: 1000, margin: "0 auto" }}>

      <h1 style={{ fontSize: 22, fontWeight: 600, marginBottom: "1.5rem" }}>
        Bot de trabajo — Dashboard
      </h1>

      {/* Stats */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 12, marginBottom: "2rem" }}>
        {[
          { label: "Total",     value: stats.total,      color: "#6366f1" },
          { label: "Enviadas",  value: stats.enviadas,   color: "#22c55e" },
          { label: "Skipeadas", value: stats.skip_match, color: "#f59e0b" },
          { label: "Errores",   value: stats.errores,    color: "#ef4444" },
        ].map(s => (
          <div key={s.label} style={{
            background: "#f8f8f8", borderRadius: 10, padding: "1rem",
            borderTop: `3px solid ${s.color}`
          }}>
            <p style={{ fontSize: 13, color: "#666", margin: 0 }}>{s.label}</p>
            <p style={{ fontSize: 28, fontWeight: 600, margin: "4px 0 0", color: s.color }}>{s.value}</p>
          </div>
        ))}
      </div>

      {/* Botón iniciar */}
      <button
        onClick={iniciarBot}
        disabled={botActivo}
        style={{
          background: botActivo ? "#ccc" : "#6366f1",
          color: "#fff", border: "none", borderRadius: 8,
          padding: "10px 24px", fontSize: 14, cursor: botActivo ? "not-allowed" : "pointer",
          marginBottom: "2rem"
        }}
      >
        {botActivo ? "Bot corriendo..." : "Iniciar bot"}
      </button>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24 }}>

        {/* Logs */}
        <div>
          <h2 style={{ fontSize: 15, fontWeight: 600, marginBottom: 8 }}>Logs en tiempo real</h2>
          <div ref={logsRef} style={{
            background: "#111", color: "#eee", borderRadius: 8,
            padding: "1rem", height: 300, overflowY: "auto",
            fontFamily: "monospace", fontSize: 12, lineHeight: 1.6
          }}>
            {logs.length === 0
              ? <span style={{ color: "#555" }}>Esperando logs...</span>
              : logs.map((l, i) => (
                <div key={i} style={{
                  color: l.includes("ERROR") ? "#ef4444"
                       : l.includes("OK")    ? "#22c55e"
                       : l.includes("SKIP")  ? "#f59e0b"
                       : "#eee"
                }}>{l}</div>
              ))
            }
          </div>
        </div>

        {/* Tabla de aplicaciones */}
        <div>
          <h2 style={{ fontSize: 15, fontWeight: 600, marginBottom: 8 }}>Últimas aplicaciones</h2>
          <div style={{ height: 300, overflowY: "auto", borderRadius: 8, border: "1px solid #eee" }}>
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
              <thead>
                <tr style={{ background: "#f8f8f8", position: "sticky", top: 0 }}>
                  <th style={{ padding: "8px 12px", textAlign: "left", fontWeight: 500 }}>Empresa</th>
                  <th style={{ padding: "8px 12px", textAlign: "left", fontWeight: 500 }}>Puesto</th>
                  <th style={{ padding: "8px 12px", textAlign: "left", fontWeight: 500 }}>Estado</th>
                </tr>
              </thead>
              <tbody>
                {apps.map(a => (
                  <tr key={a.id} style={{ borderTop: "1px solid #f0f0f0" }}>
                    <td style={{ padding: "8px 12px", color: "#444" }}>{a.empresa}</td>
                    <td style={{ padding: "8px 12px", color: "#444" }}>{a.puesto}</td>
                    <td style={{ padding: "8px 12px" }}>
                      <span style={{
                        background: colorEstado[a.estado] + "22",
                        color: colorEstado[a.estado] || "#888",
                        padding: "2px 8px", borderRadius: 20, fontSize: 11
                      }}>
                        {a.estado}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

      </div>
    </div>
  )
}