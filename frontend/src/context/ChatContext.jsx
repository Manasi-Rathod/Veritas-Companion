import { createContext, useContext, useMemo, useState } from "react";
import { sendChatMessage } from "../api";

const ChatContext = createContext(null);

const loadingStages = [
  "Retrieving scripture...",
  "Checking grounding...",
  "Running moderation...",
  "Generating response...",
];

export function ChatProvider({ children }) {
  const [denomination, setDenomination] = useState("Neutral");
  const [memory, setMemory] = useState({
    preferred_denomination: "Neutral",
    preferred_translation: "WEB",
    recent_questions: [],
  });
  const [messages, setMessages] = useState([
    {
      id: "welcome",
      role: "assistant",
      content: "Grace and peace. I am Veritas Companion. How can I help today?",
      badges: ["Safety Checked"],
    },
  ]);
  const [isLoading, setIsLoading] = useState(false);
  const [loadingStage, setLoadingStage] = useState("");

  async function ask(message) {
    const trimmed = message.trim();
    if (!trimmed || isLoading) return;

    setMessages((current) => [
      ...current,
      { id: crypto.randomUUID(), role: "user", content: trimmed },
    ]);
    setIsLoading(true);

    let stageIndex = 0;
    setLoadingStage(loadingStages[0]);
    const interval = window.setInterval(() => {
      stageIndex = Math.min(stageIndex + 1, loadingStages.length - 1);
      setLoadingStage(loadingStages[stageIndex]);
    }, 650);

    try {
      const result = await sendChatMessage({
        message: trimmed,
        denomination,
        memory,
      });
      setMemory(result.memory);
      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: result.answer,
          badges: result.badges,
          citations: result.citations,
          retrievedContext: result.retrieved_context,
          safetyStatus: result.safety_status,
          moderationTriggered: result.moderation_triggered,
          imagePrompt: result.image_prompt,
        },
      ]);
    } catch (error) {
      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: `I could not reach the backend. ${error.message}`,
          badges: ["Needs Attention"],
        },
      ]);
    } finally {
      window.clearInterval(interval);
      setIsLoading(false);
      setLoadingStage("");
    }
  }

  function clearMemory() {
    setMemory({
      preferred_denomination: denomination,
      preferred_translation: "WEB",
      recent_questions: [],
    });
  }

  const value = useMemo(
    () => ({
      denomination,
      setDenomination,
      memory,
      clearMemory,
      messages,
      ask,
      isLoading,
      loadingStage,
    }),
    [denomination, memory, messages, isLoading, loadingStage],
  );

  return <ChatContext.Provider value={value}>{children}</ChatContext.Provider>;
}

export function useChat() {
  const context = useContext(ChatContext);
  if (!context) throw new Error("useChat must be used inside ChatProvider");
  return context;
}
