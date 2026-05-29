const defaultApiBaseUrl =
  typeof window === "undefined"
    ? "http://127.0.0.1:8001"
    : `${window.location.protocol}//${window.location.hostname}:8001`;

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || defaultApiBaseUrl;

export async function sendChatMessage(payload) {
  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(`Chat request failed with ${response.status}`);
  }

  return response.json();
}

export async function getHealth() {
  const response = await fetch(`${API_BASE_URL}/health`);
  if (!response.ok) throw new Error("Backend is not ready");
  return response.json();
}
