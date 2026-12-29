# BEY-CYBER-AGENT (`BEY-ENTERPRISE-OS`)

Harici keşif ve zafiyet tarama araçlarını asenkron olarak orkestre eden, canlı terminal log akışı ve yapay zeka destekli analiz raporu sunan siber güvenlik platformu.

> **Yasal Uyarı:** Bu araç yalnızca sahip olduğunuz veya yazılı test izniniz bulunan sistemlerde yetkili güvenlik testleri ve eğitim amaçlı kullanılmalıdır.

## Mimari ve Özellikler

- **FastAPI Backend (`backend/`):**
  - `POST /api/scan/start`: Hedef IP/alan adı için arka planda çok aşamalı tarama başlatır (`Subfinder → Nmap → WhatWeb → AI Keşif Analizi → Katana → FFUF → AI Nuclei Komut Üretimi & Tarama → AI Final Pentest Raporu`).
  - `WS /ws/scan-logs`: Alt süreçlerin (`subprocess`) ham çıktılarını ve AI analiz sonuçlarını canlı olarak istemciye aktarır.
  - `GET /api/scan/history`: SQLAlchemy + SQLite (`bey_enterprise.db`) üzerinde saklanan son tarama kayıtlarını döndürür.
  - `ai_engine_v2.py`: Groq API (`GROQ_API_KEY`) üzerinden keşif analizi (`llama3-8b-8192`), Nuclei komut üretimi ve kurumsal pentest özet raporu (`mixtral-8x7x-32768`) oluşturur.
- **Next.js Frontend (`frontend/`):**
  - Next.js 16 + React 19 + TypeScript + Tailwind CSS v4 ile geliştirilmiş terminal temalı kontrol paneli (`page.tsx`) ve canlı WebSocket log ekranı (`components/TerminalView.tsx`).
- **Bağımsız Yardımcı Modüller (Kök Dizin):**
  - `scanner.py`: `subfinder`, `nmap`, `katana`, `ffuf` ve `nuclei` için senkron Python sarmalayıcısı.
  - `ai_engine.py`: GitHub Models Azure endpoint'i (`GITHUB_TOKEN`, `gpt-4o`) üzerinden tarama analizi ve çözüm önerisi üretir.
  - `wordlist.txt`: FFUF dizin keşfi için temel kelime listesi.

## Kullanılan Teknolojiler

- **Backend:** Python 3.11+, FastAPI, Uvicorn, WebSockets, SQLAlchemy (SQLite), Pydantic, Groq SDK, `python-dotenv`
- **Frontend:** Next.js 16, React 19, TypeScript, Tailwind CSS v4, Axios, Lucide React
- **Harici Tarama Araçları:** Nmap, Subfinder, Katana, FFUF, Nuclei, WhatWeb

## Proje Yapısı

```text
BEY-CYBER-AGENT/
├── backend/
│   ├── main.py              # FastAPI REST API + WebSocket sunucusu
│   ├── scanner_engine.py    # Asenkron harici tarama aracı orkestratörü
│   ├── ai_engine_v2.py      # Groq API tabanlı AI analiz motoru
│   ├── database.py          # SQLAlchemy SQLite modelleri
│   ├── requirements.txt     # Backend Python bağımlılıkları
│   └── .env.example         # GROQ_API_KEY şablonu
├── frontend/
│   ├── package.json
│   └── src/
│       ├── app/page.tsx             # Ana kontrol arayüzü
│       ├── app/layout.tsx           # Uygulama yerleşimi
│       └── components/TerminalView.tsx  # Canlı WebSocket log terminali
├── scanner.py               # Bağımsız tarama yardımcı sınıfı
├── ai_engine.py             # GitHub Models (Azure) AI yardımcı sınıfı
├── wordlist.txt             # FFUF dizin tarama listesi
└── .env.example             # GITHUB_TOKEN şablonu
```

## Kurulum ve Çalıştırma

### 1. Harici Güvenlik Araçları
Büyük binary boyutları nedeniyle `nuclei`, `katana`, `subfinder` ve `ffuf` çalıştırılabilir dosyaları repoya dahil edilmemiştir. Kullanmak için resmi kaynaklardan indirip proje kök dizinine yerleştirin veya sistem `PATH`'ine ekleyin:
- [ProjectDiscovery Subfinder](https://github.com/projectdiscovery/subfinder)
- [ProjectDiscovery Katana](https://github.com/projectdiscovery/katana)
- [ProjectDiscovery Nuclei](https://github.com/projectdiscovery/nuclei)
- [FFUF](https://github.com/ffuf/ffuf)
- [Nmap](https://nmap.org/) ve (opsiyonel) [WhatWeb](https://github.com/urbanadventurer/WhatWeb)

### 2. Backend Kurulumu

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# backend/.env içine kendi GROQ_API_KEY değerinizi ekleyin
uvicorn main:app --reload --port 8000
```

### 3. Frontend Kurulumu

```bash
cd frontend
npm install
npm run dev
```

Tarayıcıda `http://localhost:3000` adresini açın. Frontend varsayılan olarak `http://localhost:8000` ve `ws://localhost:8000/ws/scan-logs` üzerinden backend'e bağlanır.
