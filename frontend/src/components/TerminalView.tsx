"use client";

import { useEffect, useRef, useState } from "react";

export default function TerminalView() {
  const [logs, setLogs] = useState<{ text: string; type: 'info'|'warning'|'error'|'success' }[]>([]);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const ws = new WebSocket("ws://localhost:8000/ws/scan-logs");

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.message) {
          let type: 'info'|'warning'|'error'|'success' = 'info';
          const msgLower = data.message.toLowerCase();
          
          if (msgLower.includes("hata") || msgLower.includes("❌") || msgLower.includes("bulgu") || msgLower.includes("fail")) type = 'error';
          else if (msgLower.includes("uyarı") || msgLower.includes("⚠️") || msgLower.includes("warn")) type = 'warning';
          else if (msgLower.includes("başarı") || msgLower.includes("✅") || msgLower.includes("ok")) type = 'success';

          setLogs((prev) => [...prev, { text: data.message, type }]);
        }
      } catch (e) {
        setLogs((prev) => [...prev, { text: event.data, type: 'info' }]);
      }
    };

    return () => {
      ws.close();
    };
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [logs]);

  return (
    <div className="h-full flex flex-col hacker-border bg-black relative">
      
      {/* Terminal Header */}
      <div className="bg-hacker-darkgreen border-b border-hacker-green px-4 py-2 flex justify-between items-center text-xs">
        <span>root@bey-enterprise-os: /var/log/attack_vector</span>
        <span className="opacity-80">-- LIVE_FEED --</span>
      </div>

      {/* Terminal Content */}
      <div className="flex-1 overflow-y-auto p-4 text-sm leading-relaxed">
        {logs.length === 0 ? (
          <div className="text-hacker-gray animate-pulse">
            {'>'} SYSTEM INITIALIZED. WAITING FOR DIRECTIVES...
          </div>
        ) : (
          logs.map((log, index) => {
            let prefix = "[*]";
            let textColor = "text-hacker-green opacity-90";

            if (log.type === 'error') {
              prefix = "[-]";
              textColor = "text-red-500 font-bold text-glow-white";
            } else if (log.type === 'warning') {
              prefix = "[!]";
              textColor = "text-yellow-400";
            } else if (log.type === 'success') {
              prefix = "[+]";
              textColor = "text-glow font-bold text-hacker-green";
            }

            return (
              <div key={index} className={`mb-1 break-all flex gap-3 ${textColor}`}>
                <span className="opacity-50 shrink-0">
                  {new Date().toLocaleTimeString('tr-TR', { hour12: false })}
                </span>
                <span className="shrink-0 font-bold">{prefix}</span>
                <span className="tracking-wide">
                  {log.text.replace(/❌|⚠️|✅|🔥|🧠|🛡️|🤖|💥|🌐|🕷️|👻/g, '')} {/* Remove emojis for pure terminal look */}
                </span>
              </div>
            );
          })
        )}
        <div className="text-hacker-green mt-2 animate-blink">{'>'}_</div>
        <div ref={bottomRef} />
      </div>
    </div>
  );
}
