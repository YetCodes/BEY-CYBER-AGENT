import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

class AIEngineV2:
    def __init__(self):
        # API Key'i doğrudan al, yoksa hata atma ama çalışırken uyarı ver
        self.api_key = os.getenv("GROQ_API_KEY")
        if self.api_key:
            self.client = Groq(api_key=self.api_key)
        else:
            self.client = None

    def _call_groq(self, prompt, model="llama3-8b-8192", temperature=0.2):
        if not self.client:
            return "❌ Sistem Hatası: GROQ_API_KEY bulunamadı. Lütfen .env dosyasına ekleyin."
        
        try:
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "Sen kıdemli bir Siber Güvenlik Uzmanı ve Sızma Testi Analistisin. Her zaman TÜRKÇE, net ve profesyonel cevaplar ver. Markdown formatını aktif kullan."
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                model=model,
                temperature=temperature,
            )
            return chat_completion.choices[0].message.content
        except Exception as e:
            return f"❌ AI İstek Hatası: {str(e)}"

    def analyze_recon(self, nmap_data, subdomains, tech_stack):
        prompt = f"""
        Aşağıdaki keşif verilerini analiz et ve potansiyel saldırı yüzeylerini (attack vectors) belirle.
        
        Nmap Verisi:
        {nmap_data[:1500]}
        
        Alt Alan Adları:
        {subdomains[:1000]}
        
        Teknoloji Yığını:
        {tech_stack[:1000]}
        
        Sadece en kritik noktaları ve acil bakılması gereken yerleri maddeler halinde listele.
        """
        return self._call_groq(prompt)

    def generate_nuclei_command(self, target_url, active_ports):
        prompt = f"""
        Hedef: {target_url}
        Açık Portlar: {active_ports}
        
        Bu hedef için en uygun Nuclei komutunu üret. 
        SADECE komutu ver, açıklama yapma.
        Sadece şu tag'leri kullanabilirsin: cve,xss,sqli,lfi,rce,config,panel,misconfig
        Örnek format: ./nuclei.exe -u {target_url} -tags cve,xss -silent
        """
        cevap = self._call_groq(prompt, temperature=0.1)
        cevap = cevap.replace('```bash', '').replace('```', '').replace('\n', '').strip()
        if not cevap.startswith('./nuclei'):
             cevap = f"./nuclei.exe -u {target_url} -tags cve,xss,sqli,lfi -severity low,medium,high,critical -silent"
        return cevap

    def generate_final_report(self, target, all_vulnerabilities):
        prompt = f"""
        Hedef {target} üzerinde gerçekleştirilen tarama sonucunda aşağıdaki zafiyetler bulunmuştur:
        
        Bulgular:
        {all_vulnerabilities[:3000]}
        
        Lütfen profesyonel bir Pentest Raporu Özeti (Executive Summary) yaz.
        1. Bulunan en kritik zafiyetleri açıkla.
        2. Bunların kurumsal risklerini belirt.
        3. Adım adım çözüm reçetesi (Remediation) sun.
        """
        return self._call_groq(prompt, model="mixtral-8x7x-32768", temperature=0.3)
