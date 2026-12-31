import { useCallback, useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, Day, RequestRow, Summary } from "./api";
import TestPrompt from "./TestPrompt";

const formatCost = (value: number) => `$${value.toFixed(value < 0.01 ? 6 : 2)}`;
const formatSeconds = (ms: number) => `${(ms / 1000).toFixed(1)} s`;

export default function App() {
  const [days, setDays] = useState(14);
  const [summary, setSummary] = useState<Summary>();
  const [daily, setDaily] = useState<Day[]>([]);
  const [rows, setRows] = useState<RequestRow[]>([]);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    try {
      const [stats, recent] = await Promise.all([
        api<{ summary: Summary; daily: Day[] }>(`/stats?days=${days}`),
        api<RequestRow[]>("/requests?limit=15"),
      ]);
      setSummary(stats.summary);
      setDaily(stats.daily);
      setRows(recent);
      setError("");
    } catch {
      setError("Could not load the data. The server may be waking up, so try Refresh in a minute.");
    }
  }, [days]);

  useEffect(() => {
    load();
  }, [load]);

  const cards = summary && [
    { label: "Requests", value: summary.requests.toString() },
    { label: "Average response time", value: formatSeconds(summary.avg_latency_ms) },
    { label: "95th percentile", value: formatSeconds(summary.p95_latency_ms) },
    { label: "Estimated cost", value: formatCost(summary.cost_usd) },
    { label: "Failure rate", value: `${summary.failure_rate.toFixed(1)}%` },
  ];

  const chartData = daily.map((d) => ({ ...d, label: d.day.slice(5) }));

  return (
    <main>
      <header>
        <div>
          <h1>AI Usage Monitor</h1>
          <p className="muted">Cost, speed and errors for AI requests.</p>
        </div>
        <div className="controls">
          <select aria-label="Period" value={days} onChange={(e) => setDays(Number(e.target.value))}>
            <option value={7}>Last 7 days</option>
            <option value={14}>Last 14 days</option>
            <option value={30}>Last 30 days</option>
          </select>
          <button onClick={load}>Refresh</button>
        </div>
      </header>

      {error && <p className="error" role="alert">{error}</p>}

      <div className="stats">
        {cards?.map((card) => (
          <div className="card" key={card.label}>
            <p className="muted">{card.label}</p>
            <p className="value">{card.value}</p>
          </div>
        ))}
      </div>

      <div className="charts">
        <section className="card">
          <h2>Requests per day</h2>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={chartData}>
              <CartesianGrid vertical={false} stroke="#e5e7eb" />
              <XAxis dataKey="label" fontSize={12} />
              <YAxis allowDecimals={false} fontSize={12} width={36} />
              <Tooltip />
              <Legend />
              <Bar dataKey="succeeded" name="Succeeded" stackId="a" fill="#1d4ed8" />
              <Bar dataKey="failed" name="Failed" stackId="a" fill="#b91c1c" />
            </BarChart>
          </ResponsiveContainer>
        </section>

        <section className="card">
          <h2>Estimated cost per day</h2>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={chartData}>
              <CartesianGrid vertical={false} stroke="#e5e7eb" />
              <XAxis dataKey="label" fontSize={12} />
              <YAxis fontSize={12} width={72} tickFormatter={(v) => formatCost(Number(v))} />
              <Tooltip formatter={(v) => formatCost(Number(v))} />
              <Bar dataKey="cost_usd" name="Cost" fill="#0f766e" />
            </BarChart>
          </ResponsiveContainer>
        </section>
      </div>

      <TestPrompt onSent={load} />

      <section className="card table-card">
        <h2>Recent requests</h2>
        <table>
          <thead>
            <tr>
              <th>Time</th>
              <th>App</th>
              <th>Model</th>
              <th>Response time</th>
              <th>Tokens</th>
              <th>Cost</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.id}>
                <td>{new Date(row.created_at).toLocaleString()}</td>
                <td>{row.app_name}</td>
                <td>{row.model}</td>
                <td>{formatSeconds(row.latency_ms)}</td>
                <td>{row.input_tokens + row.output_tokens}</td>
                <td>{formatCost(Number(row.cost_usd))}</td>
                <td>
                  <span className={row.success ? "status ok" : "status failed"} title={row.error ?? ""}>
                    {row.success ? "OK" : "Failed"}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {rows.length === 0 && <p className="muted">No requests yet.</p>}
      </section>

      <p className="muted">Costs are estimates at paid rates. Days are counted in UTC.</p>
    </main>
  );
}
