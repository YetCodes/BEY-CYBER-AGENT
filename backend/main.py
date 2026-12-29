from fastapi import FastAPI, WebSocket, WebSocketDisconnect, BackgroundTasks, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import asyncio
from pydantic import BaseModel
import json

from database import get_db, ScanResult
from ai_engine_v2 import AIEngineV2
from scanner_engine import ScannerEngine

app = FastAPI(title="BEY-ENTERPRISE-OS API")

# CORS ayarları (Frontend'den gelen isteklere izin ver)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Geliştirme aşamasında her şeye izin ver
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servis Başlatmaları
ai_engine = AIEngineV2()
scanner_engine = ScannerEngine()

# WebSockets Bağlantı Yöneticisi
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                pass # Hata durumunda yoksay

manager = ConnectionManager()

# Pydantic Modelleri
class ScanRequest(BaseModel):
    target: str
    scan_type: str = "comprehensive" # "quick", "comprehensive", "autonomous"

@app.get("/")
def read_root():
    return {"status": "BEY-ENTERPRISE-OS Backend is running. 🚀"}

@app.websocket("/ws/scan-logs")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # İstemciden veri bekleniyor (Ping/Pong için)
            data = await websocket.receive_text()
            await websocket.send_text(f"Gelen mesaj alındı: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)

async def process_scan(target: str, scan_id: int, db: Session):
    queue = asyncio.Queue()
    
    # Kuyruktan gelen logları WebSocket üzerinden yayınlayan asenkron görev
    async def log_broadcaster():
        while True:
            msg = await queue.get()
            if msg is None: # Çıkış sinyali
                break
            await manager.broadcast(msg)
            queue.task_done()
            
    broadcaster_task = asyncio.create_task(log_broadcaster())
    
    await manager.broadcast(json.dumps({"type": "status", "message": f"🔥 {target} için tarama operasyonu başlatıldı..."}))
    
    try:
        # 1. Subfinder
        subdomains = await scanner_engine.scan_subfinder(target, queue)
        
        # 2. Nmap
        nmap_data = await scanner_engine.scan_nmap(target, queue)
        
        # 3. WhatWeb
        tech_stack = await scanner_engine.scan_whatweb(target, queue)
        
        # --- Ara Analiz ---
        await manager.broadcast(json.dumps({"type": "ai_status", "message": "🧠 AI Keşif Verilerini Analiz Ediyor..."}))
        recon_analysis = ai_engine.analyze_recon(nmap_data, subdomains, tech_stack)
        await manager.broadcast(json.dumps({"type": "ai_report", "data": recon_analysis}))
        
        # 4. Katana (Sadece ana hedef için örnekleme amaçlı)
        target_url = target if target.startswith("http") else f"http://{target}"
        katana_data = await scanner_engine.scan_katana(target_url, queue)
        
        # 5. FFUF
        ffuf_data = await scanner_engine.scan_ffuf(target_url, queue=queue)
        
        # 6. Nuclei Komut Üretimi ve Tarama
        await manager.broadcast(json.dumps({"type": "ai_status", "message": "🤖 AI Nuclei Saldırı Stratejisi Kuruyor..."}))
        # Not: Port parse etme işlemi eklenecek, şimdilik dummy
        nuclei_cmd = ai_engine.generate_nuclei_command(target_url, "Belirlenemedi")
        
        await manager.broadcast(json.dumps({"type": "status", "message": f"💥 Nuclei çalıştırılıyor: {nuclei_cmd}"}))
        nuclei_data = await scanner_engine.scan_nuclei(nuclei_cmd, queue=queue)
        
        # 7. Final Raporu
        await manager.broadcast(json.dumps({"type": "ai_status", "message": "🛡️ AI Final Pentest Raporunu Hazırlıyor..."}))
        final_report = ai_engine.generate_final_report(target, nuclei_data)
        
        # DB Güncellemesi (Temsili)
        db_scan = db.query(ScanResult).filter(ScanResult.id == scan_id).first()
        if db_scan:
            db_scan.status = "Completed"
            db_scan.subdomains = subdomains
            db_scan.open_ports = nmap_data
            db_scan.tech_stack = tech_stack
            db_scan.katana_urls = katana_data
            db_scan.directories = ffuf_data
            db_scan.vulnerabilities = nuclei_data
            db_scan.ai_report = final_report
            db.commit()
            
        await manager.broadcast(json.dumps({"type": "final_report", "data": final_report}))
        await manager.broadcast(json.dumps({"type": "status", "message": "✅ Tüm operasyonlar başarıyla tamamlandı!"}))

    except Exception as e:
        await manager.broadcast(json.dumps({"type": "error", "message": f"❌ Kritik Hata: {str(e)}"}))
        db_scan = db.query(ScanResult).filter(ScanResult.id == scan_id).first()
        if db_scan:
            db_scan.status = "Failed"
            db.commit()
    finally:
        await queue.put(None) # Broadcaster'ı durdur
        await broadcaster_task

@app.post("/api/scan/start")
async def start_scan(request: ScanRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    # Veritabanına yeni tarama kaydı ekle
    new_scan = ScanResult(
        target=request.target,
        scan_type=request.scan_type,
        status="Running"
    )
    db.add(new_scan)
    db.commit()
    db.refresh(new_scan)
    
    # Tarama işlemini arka planda başlat
    background_tasks.add_task(process_scan, request.target, new_scan.id, db)
    
    return {
        "message": "Scan started successfully.",
        "scan_id": new_scan.id,
        "target": request.target
    }

@app.get("/api/scan/history")
def get_history(db: Session = Depends(get_db)):
    scans = db.query(ScanResult).order_by(ScanResult.start_time.desc()).limit(10).all()
    return scans
