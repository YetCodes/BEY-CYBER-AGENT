import requests
import streamlit as st
import time
import os
import re
from dotenv import load_dotenv

load_dotenv()

class AIEngine:
    def __init__(self):
        # 1. Aİ TOKEN - Hardcoded riskli token KALDIRILDI!
        self.api_key = os.getenv("GITHUB_TOKEN")
        if not self.api_key:
            try:
                self.api_key = st.secrets.get("GITHUB_TOKEN", "")
            except:
                self.api_key = ""
                
        # 2. GITHUB MODELS (Azure) API URL'Sİ
        self.api_url = "https://models.inference.ai.azure.com/chat/completions"

    def _call_ai(self, prompt, max_retries=3):
        """API isteklerini atar, 429 (Hız Sınırı) hatası alırsa bekleyip tekrar dener."""
        if not self.api_key:
            return "❌ API Hatası: Geçersiz veya Eksik GitHub Token. Lütfen .env dosyasına GITHUB_TOKEN ekleyin."
            
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "gpt-4o", 
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.1
        }
        # 429 Hata Koruması: Çökmek yerine 10 saniye bekler ve 3 kere şansını dener
        for attempt in range(max_retries):
            try:
                response = requests.post(self.api_url, headers=headers, json=payload, timeout=60)
                
                if response.status_code == 200:
                    return response.json()['choices'][0]['message']['content'].strip()
                elif response.status_code == 429:
                    time.sleep(10) # 10 saniye bekle ve tekrar istek at
                    continue
                elif response.status_code == 401:
                    return "❌ API Hatası: Geçersiz GitHub Token. Lütfen token'ı kontrol edin."
                else:
                    return f"❌ API Hatası: {response.status_code} - {response.text}"
            except Exception as e:
                return f"❌ Bağlantı Hatası: {str(e)}"
                
        return "❌ API Hatası: 429 - Çok fazla istek atıldı. GitHub hız sınırına takıldık."

    def analiz_et(self, nmap_verisi):
        if not nmap_verisi or len(nmap_verisi.strip()) < 10:
            return "Analiz edilecek yeterli Nmap verisi bulunamadı."
            
        # Token limitini aşmamak için veriyi kısaltıyoruz
        kisaltilmis_nmap = nmap_verisi[:3000]
        prompt = f"""Sen profesyonel bir Siber Güvenlik Analistisin. Aşağıdaki Nmap taramasını TÜRKÇE analiz et:
        {kisaltilmis_nmap}
        1. Açık portları listele.
        2. Servis versiyonlarına göre riskleri açıkla. Kısa ve maddeler halinde olsun."""
        return self._call_ai(prompt)

    def subdomain_analiz_et(self, subdomain_verisi):
        if not subdomain_verisi or "bulunamadı" in subdomain_verisi.lower() or "hata" in subdomain_verisi.lower():
            return "Analiz edilecek geçerli subdomain verisi bulunamadı."
            
        kisaltilmis_sub = subdomain_verisi[:2000]
        prompt = f"""Sen profesyonel bir Siber Güvenlik Analistisin. Aşağıdaki subdomainleri TÜRKÇE analiz et:
        {kisaltilmis_sub}
        Kritik hedefleri belirle ve saldırı yüzeyi açısından kısaca yorumla."""
        return self._call_ai(prompt)

    def ai_komut_uret(self, hedef_url, katana_ve_ffuf_ozeti=""):
        prompt = f"""Sen bir Siber Güvenlik Uzmanısın. Nuclei için hedefe uygun bir komut üret.
        Hedef: {hedef_url}
        Ek Bilgi: {katana_ve_ffuf_ozeti}
        
        KURALLAR:
        1. SADECE `./nuclei.exe` ile başla. echo, bash veya pipe KOYMA.
        2. SADECE şu parametreleri kullan: -tags cve,xss,sqli,lfi,rce,config,panel -severity low,medium,high,critical -timeout 5 -silent
        3. KESİNLİKLE kendi kafandan parametre uydurma! (-stats, -stats-interval, -rate-limit, -bulk-size gibi parametreleri ASLA EKLEME).
        4. Komuta hedefin kendisini `-u {hedef_url}` formatında KESİNLİKLE EKLE.
        5. Sadece tek satır komut yaz. Açıklama yapma."""
        cevap = self._call_ai(prompt)
        
        # Regex tabanlı kesin temizlik:
        # 1. Backtick ve markdown kalıntılarını siliyoruz
        temizlenmis = re.sub(r'```(?:bash)?\s*', '', cevap)
        temizlenmis = re.sub(r'```', '', temizlenmis)
        
        # 2. Sadece satır içi komutu alıyoruz, \n kısımlarını boşluğa çeviriyoruz
        temizlenmis = temizlenmis.replace('\n', ' ').replace('\r', '').strip()
        
        # 3. İstenmeyen pipe ve komut parçalarını siliyoruz
        if "|" in temizlenmis: 
            temizlenmis = temizlenmis.split("|")[-1].strip()
            
        # 4. Kendi koyduğu parametreleri engelleme (Artık '-u ' yasaklı değil)
        for yasakli in ["-katana", "-list", "-headless", "-stats", "-rate-limit"]:
            if yasakli in temizlenmis: 
                temizlenmis = temizlenmis.split(yasakli)[0].strip()
        
        # 5. Başlangıç doğrulaması
        if temizlenmis.startswith("./nuclei") or temizlenmis.startswith("nuclei"):
            return temizlenmis
            
        return f"./nuclei.exe -u {hedef_url} -tags cve,xss,sqli,lfi -severity low,medium,high,critical -timeout 5 -silent"

    def cozum_onerisi_sun(self, nuclei_verisi):
        if not nuclei_verisi.strip() or "zafiyet bulamadı" in nuclei_verisi.lower():
            return "Sistemde bilinen kritik bir zafiyet tespit edilmedi."
        
        kisaltilmis_veri = nuclei_verisi[:3000] 
        prompt = f"""Sen Baş Danışman bir Siber Güvenlik Uzmanısın. Aşağıdaki zafiyetleri profesyonelce analiz et:
        {kisaltilmis_veri}
        1. En kritik zafiyetlerin tipini ve sömürülme mantığını açıkla.
        2. ADIM ADIM teknik çözüm reçetesi sun. TÜRKÇE ve net olsun."""
        return self._call_ai(prompt)