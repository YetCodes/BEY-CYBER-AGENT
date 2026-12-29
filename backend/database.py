from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime
import os

DATABASE_URL = "sqlite:///./bey_enterprise.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class ScanResult(Base):
    __tablename__ = "scan_results"

    id = Column(Integer, primary_key=True, index=True)
    target = Column(String, index=True)
    scan_type = Column(String) # Hızlı, Kapsamlı, Otonom
    status = Column(String) # Running, Completed, Failed
    start_time = Column(DateTime, default=datetime.datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    
    # Raw Results
    subdomains = Column(JSON, nullable=True)
    open_ports = Column(Text, nullable=True)
    tech_stack = Column(JSON, nullable=True) # WhatWeb vb.
    directories = Column(Text, nullable=True) # FFUF
    katana_urls = Column(Text, nullable=True)
    
    # Vulnerabilities
    vulnerabilities = Column(Text, nullable=True) # Nuclei, Nikto, Subjack
    
    # AI Analysis
    ai_report = Column(Text, nullable=True)

# Veritabanını oluştur (eğer yoksa)
Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
