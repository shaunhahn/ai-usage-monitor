import { FormEvent, useEffect, useState } from "react";
import { api } from "./api";

export default function TestPrompt({ onSent }: { onSent: () => void }) {
  const [models, setModels] = useState<string[]>([]);
  const [model, setModel] = useState("");
  const [prompt, setPrompt] = useState("");
  const [reply, setReply] = useState("");
  const [error, setError] = useState("");
  const [sending, setSending] = useState(false);

  useEffect(() => {
    api<string[]>("/models")
      .then((list) => {
        setModels(list);
        setModel(list[0]);
      })
      .catch(() => setError("Could not load the list of models."));
  }, []);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setSending(true);
    setReply("");
    setError("");
    try {
      const data = await api<{ reply: string }>("/chat", { prompt, model, app_name: "dashboard" });
      setReply(data.reply);
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "The request failed.");
    } finally {
      setSending(false);
      onSent();
    }
  }

  return (
    <section className="card">
      <h2>Send a test prompt</h2>
      <p className="muted">Please do not enter personal information.</p>
      <form onSubmit={handleSubmit}>
        <select aria-label="Model" value={model} onChange={(e) => setModel(e.target.value)}>
          {models.map((name) => (
            <option key={name}>{name}</option>
          ))}
        </select>
        <input
          aria-label="Prompt"
          value={prompt}
          maxLength={2000}
          placeholder="Ask something short"
          onChange={(e) => setPrompt(e.target.value)}
        />
        <button disabled={!prompt.trim() || !model || sending}>{sending ? "Sending..." : "Send"}</button>
      </form>
      {reply && <p className="reply">{reply}</p>}
      {error && <p className="error" role="alert">{error}</p>}
    </section>
  );
}
