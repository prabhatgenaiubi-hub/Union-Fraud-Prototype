import { useEffect, useState } from "react";

import { Card } from "../components/common/Card";
import { ErrorState } from "../components/common/ErrorState";
import { useAssistantExplain } from "../hooks/useAssistant";
import { useTransactions } from "../hooks/useTransactions";

const promptChips = [
  "Explain this alert",
  "Summarize behavioural anomalies",
  "Draft investigation report",
  "Draft customer verification",
];

export const AssistantPage = () => {
  const transactionsQuery = useTransactions({ page: 1, page_size: 50, sort_by: "transaction_timestamp", sort_order: "desc" });
  const assistantMutation = useAssistantExplain();

  const [transactionId, setTransactionId] = useState("");
  const [question, setQuestion] = useState("Explain this alert");
  const [messages, setMessages] = useState<Array<{ role: "user" | "assistant"; content: string }>>([]);

  useEffect(() => {
    if (!transactionId && transactionsQuery.data?.items[0]) {
      setTransactionId(transactionsQuery.data.items[0].transaction_id);
    }
  }, [transactionId, transactionsQuery.data]);

  const ask = async (customQuestion?: string) => {
    const q = customQuestion ?? question;
    if (!transactionId || !q.trim()) return;

    setMessages((prev) => [...prev, { role: "user", content: q }]);
    try {
      const response = await assistantMutation.mutateAsync({ transaction_id: transactionId, question: q });
      setMessages((prev) => [...prev, { role: "assistant", content: response.answer }]);
    } catch (error: unknown) {
      const errorMessage = error instanceof Error 
        ? error.message 
        : "Failed to get assistant response. Please check that the backend is running and Ollama is accessible.";
      setMessages((prev) => [...prev, { role: "assistant", content: `Error: ${errorMessage}` }]);
    }
  };

  if (transactionsQuery.isError) {
    return <ErrorState message="Unable to load transactions for assistant context." />;
  }

  return (
    <div className="grid gap-4 lg:grid-cols-12">
      <Card className="space-y-3 lg:col-span-4">
        <h2 className="font-heading text-lg font-semibold">Assistant Controls</h2>
        <label className="text-xs text-muted">Transaction Context</label>
        <select
          className="w-full rounded-lg border border-border bg-white px-3 py-2 text-sm"
          value={transactionId}
          onChange={(event) => setTransactionId(event.target.value)}
        >
          {(transactionsQuery.data?.items ?? []).map((item) => (
            <option key={item.transaction_id} value={item.transaction_id}>
              {item.transaction_id}
            </option>
          ))}
        </select>

        <label className="text-xs text-muted">Question</label>
        <textarea
          className="min-h-28 w-full rounded-lg border border-border px-3 py-2 text-sm"
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
        />
        <button type="button" onClick={() => void ask()} className="rounded-lg bg-primary px-3 py-2 text-sm font-semibold text-white">
          Ask Assistant
        </button>

        <div className="flex flex-wrap gap-2">
          {promptChips.map((chip) => (
            <button
              key={chip}
              type="button"
              className="rounded-full border border-border px-3 py-1 text-xs hover:bg-slate-50"
              onClick={() => {
                setQuestion(chip);
                void ask(chip);
              }}
            >
              {chip}
            </button>
          ))}
        </div>
      </Card>

      <Card className="space-y-3 lg:col-span-8">
        <h2 className="font-heading text-lg font-semibold">Conversation</h2>
        <div className="h-[560px] space-y-2 overflow-y-auto rounded-lg border border-border bg-slate-50 p-3">
          {messages.map((message, index) => (
            <div
              key={`${message.role}-${index}`}
              className={`max-w-[88%] rounded-lg px-3 py-2 text-sm ${
                message.role === "user"
                  ? "ml-auto bg-primary text-white"
                  : "border border-border bg-white text-slate-800"
              }`}
            >
              {message.content}
            </div>
          ))}
          {!messages.length ? <p className="text-sm text-muted">Ask a context-grounded alert question to begin.</p> : null}
        </div>
      </Card>
    </div>
  );
};
