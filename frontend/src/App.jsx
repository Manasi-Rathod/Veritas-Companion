import { ChatProvider } from "./context/ChatContext";
import { ChatWindow } from "./components/ChatWindow";
import { Sidebar } from "./components/Sidebar";

export default function App() {
  return (
    <ChatProvider>
      <main className="grid h-screen gap-5 p-5 lg:grid-cols-[340px_minmax(0,1fr)]">
        <Sidebar />
        <ChatWindow />
      </main>
    </ChatProvider>
  );
}
