"use client";

import { useState, useEffect } from "react";
import axios from "axios";
import TerminalView from "@/components/TerminalView";

export default function Home() {
  const [target, setTarget] = useState("");
  const [isScanning, setIsScanning] = useState(false);
  const [matrixText, setMatrixText] = useState("");

  useEffect(() => {
    const chars = "01010101010101100010101ABCDEF9876543210!@#$%^&*()";
    const interval = setInterval(() => {
      let result = "";
      for(let i=0; i<64; i++) {
        result += chars.charAt(Math.floor(Math.random() * chars.length));
      }
      setMatrixText(result);
    }, 100);
    return () => clearInterval(interval);
  }, []);

  const startScan = async () => {
    if (!target) return alert("ERR: TARGET_MISSING");
    setIsScanning(true);
    try {
      await axios.post("http://localhost:8000/api/scan/start", {
        target: target,
        scan_type: "comprehensive",
      });
    } catch (error) {
      console.error(error);
      alert("ERR: CONNECTION_REFUSED");
      setIsScanning(false);
    }
  };

  return (
    <div className="min-h-screen bg-hacker-grid text-hacker-green p-4 flex flex-col relative uppercase">
      <div className="scanlines"></div>

      {/* Top Header */}
      <header className="hacker-border p-4 mb-4 flex justify-between items-center bg-hacker-bg">
        <div className="flex flex-col">
          <span className="text-2xl font-bold text-glow-white">BEY-ENTERPRISE-OS v5.0</span>
          <span className="text-xs">SYSTEM_STATUS: <span className="animate-pulse-fast text-glow">ONLINE</span></span>
        </div>
        <div className="text-right text-xs opacity-80 hidden md:block w-1/3 break-all">
          SYS_DATA_STREAM: {matrixText}
        </div>
        <div className="text-right flex flex-col">
          <span>CONNECTION: <span className="text-glow-white">SECURE_RSA_4096</span></span>
          <span>LOCATION: <span className="animate-pulse">CLASSIFIED</span></span>
        </div>
      </header>

      {/* Main Grid */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-12 gap-4">
        
        {/* Left Sidebar - Modules & Stats */}
        <div className="lg:col-span-3 space-y-4 flex flex-col">
          <div className="hacker-border p-4 bg-hacker-bg">
            <h2 className="text-glow-white border-b border-hacker-green pb-2 mb-4">:: MODULES ::</h2>
            <ul className="space-y-2 text-sm">
              <li className="flex justify-between"><span>[+] NMAP_CORE</span> <span>[ <span className="text-glow">OK</span> ]</span></li>
              <li className="flex justify-between"><span>[+] NUCLEI_ENGINE</span> <span>[ <span className="text-glow">OK</span> ]</span></li>
              <li className="flex justify-between"><span>[+] FFUF_BRUTEFORCE</span> <span>[ <span className="text-glow">OK</span> ]</span></li>
              <li className="flex justify-between"><span>[+] SUBFINDER_OSINT</span> <span>[ <span className="text-glow">OK</span> ]</span></li>
              <li className="flex justify-between border-t border-hacker-darkgreen pt-2 mt-2">
                <span className="text-glow-white">GROQ_AI_LINK</span> <span className="animate-pulse-fast text-glow-white">ACTIVE</span>
              </li>
              <li className="flex justify-between">
                <span>SQLITE_STORAGE</span> <span>CONNECTED</span>
              </li>
            </ul>
          </div>

          <div className="hacker-border p-4 bg-hacker-bg flex-1">
            <h2 className="text-glow-white border-b border-hacker-green pb-2 mb-4">:: THREAT_INTELLIGENCE ::</h2>
            <div className="space-y-4 text-xs opacity-80">
              <p>{'>'} AWAITING TARGET INITIALIZATION...</p>
              <p>{'>'} NETWORK INTERFACES... [ OK ]</p>
              <p>{'>'} PAYLOAD ENGINES... [ LOADED ]</p>
              <p className="mt-8 opacity-50 break-all">{matrixText.substring(0, 128)}</p>
            </div>
          </div>
        </div>

        {/* Center / Right - Operation & Terminal */}
        <div className="lg:col-span-9 flex flex-col gap-4">
          
          {/* Target Input Block */}
          <div className="hacker-border p-6 bg-hacker-bg">
            <h2 className="text-xl text-glow-white mb-4">:: TARGET_ACQUISITION ::</h2>
            <div className="flex flex-col md:flex-row gap-4 items-end">
              <div className="flex-1 w-full">
                <label className="block text-xs mb-2 opacity-80">ENTER_IP_OR_DOMAIN :</label>
                <div className="relative">
                  <span className="absolute left-4 top-4 text-glow-white">{'>'}</span>
                  <input 
                    type="text" 
                    placeholder="scanme.nmap.org"
                    value={target}
                    onChange={(e) => setTarget(e.target.value)}
                    className="w-full bg-black border-2 border-hacker-darkgreen focus:border-hacker-green pl-10 pr-4 py-4 text-hacker-green outline-none font-bold"
                  />
                </div>
              </div>
              <button 
                onClick={startScan}
                disabled={isScanning}
                className={`px-8 py-4 border-2 font-bold transition-all duration-75 w-full md:w-auto ${
                  isScanning 
                    ? "border-hacker-darkgreen text-hacker-darkgreen cursor-not-allowed" 
                    : "border-hacker-green text-hacker-bg bg-hacker-green hover:bg-black hover:text-hacker-green hover:shadow-[0_0_20px_#00ff41]"
                }`}
              >
                {isScanning ? "EXECUTING..." : "INITIATE_ATTACK"}
              </button>
            </div>
          </div>

          {/* Terminal View */}
          <div className="flex-1 min-h-[400px]">
             <TerminalView />
          </div>

        </div>
      </div>
    </div>
  );
}
