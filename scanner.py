import subprocess
import os
import shlex
import logging
import shutil

# Loglama ayarı: Arkada ne olup bittiğini bey_scanner.log dosyasına yazar
logging.basicConfig(filename="bey_scanner.log", level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

class Scanner:
    def __init__(self):
        self.proje_dizini = os.getenv("BEY_PROJECT_DIR", os.path.dirname(os.path.abspath(__file__)))
        
        self.nuclei_path = os.path.join(self.proje_dizini, "nuclei.exe")
        self.katana_path = os.path.join(self.proje_dizini, "katana.exe")
        self.subfinder_path = os.path.join(self.proje_dizini, "subfinder.exe")
        self.ffuf_path = os.path.join(self.proje_dizini, "ffuf.exe")
        self.wordlist_path = os.path.join(self.proje_dizini, "wordlist.txt")
        
        # TIMEOUT SÜRESİ 15 DAKİKAYA (900 SANİYE) 
        self.timeout = 900 

    def subfinder_tara(self, hedef_domain):
        try:
            if not os.path.exists(self.subfinder_path):
                return "Hata: subfinder.exe bulunamadı!"
            
            domain = hedef_domain.replace("http://", "").replace("https://", "").split("/")[0]
            if ":" in domain:
                domain = domain.split(":")[0]
            komut = [self.subfinder_path, "-d", domain, "-silent"]
            
            logging.info(f"Subfinder başlatıldı: {domain}")
            sonuc = subprocess.run(komut, capture_output=True, text=True, encoding='utf-8', check=False, timeout=self.timeout)
            return sonuc.stdout if sonuc.stdout.strip() else domain
        except subprocess.TimeoutExpired:
            return "Hata: Subfinder zaman aşımına uğradı."
        except Exception as e:
            logging.error(f"Subfinder hatası: {str(e)}")
            return f"Subfinder hatası: {str(e)}"

    def nmap_tara(self, hedef_ip):
        try:
            if not shutil.which("nmap"):
                return "Hata: Nmap sistemde bulunamadı! Lütfen Nmap'i yükleyin ve PATH'e ekleyin."
                
            domain = hedef_ip.replace("http://", "").replace("https://", "").split("/")[0]
            
            # Nmap porta direkt taranabilir, ancak bu parametre setiyle (F - hızlı tarama) 
            # ip veya domain vermek daha mantıklıdır. Portu atalım.
            if ":" in domain:
                domain = domain.split(":")[0]
                
            komut = ["nmap", "-Pn", "-F", "-sV", "-T4", domain]
            
            logging.info(f"Nmap başlatıldı: {domain}")
            sonuc = subprocess.run(komut, capture_output=True, text=True, encoding='utf-8', check=False, timeout=self.timeout)
            return sonuc.stdout
        except subprocess.TimeoutExpired:
            return "Hata: Nmap zaman aşımına uğradı."
        except Exception as e:
            logging.error(f"Nmap hatası: {str(e)}")
            return f"Nmap hatası: {str(e)}"

    def katana_tara(self, hedef_url):
        try:
            if not os.path.exists(self.katana_path):
                return "Hata: katana.exe bulunamadı!"
            
            komut = [self.katana_path, "-u", hedef_url, "-silent", "-nc", "-d", "3", "-ct", "5"]
            
            logging.info(f"Katana başlatıldı: {hedef_url}")
            sonuc = subprocess.run(komut, capture_output=True, text=True, encoding='utf-8', check=False, timeout=self.timeout)
            return sonuc.stdout if sonuc.stdout.strip() else "Link bulunamadı."
        except subprocess.TimeoutExpired:
            return "Hata: Katana zaman aşımına uğradı."
        except Exception as e:
            logging.error(f"Katana hatası: {str(e)}")
            return f"Katana hatası: {str(e)}"

    def ffuf_tara(self, hedef_url):
        try:
            if not os.path.exists(self.ffuf_path):
                return "Hata: ffuf.exe bulunamadı!"
            if not os.path.exists(self.wordlist_path):
                return "Hata: wordlist.txt bulunamadı! Lütfen dizine wordlist.txt ekleyin."

            if not hedef_url.endswith("/"):
                hedef_url += "/"

            # -ac parametresi eklendi: Otomatik kalibrasyon ile sahte (wildcard) sonuçları eler
            komut = [self.ffuf_path, "-u", f"{hedef_url}FUZZ", "-w", self.wordlist_path, "-t", "50", "-s", "-mc", "200,204,301,302,403", "-ac"]
            
            logging.info(f"FFUF başlatıldı: {hedef_url}")
            sonuc = subprocess.run(komut, capture_output=True, text=True, encoding='utf-8', check=False, timeout=self.timeout)
            return sonuc.stdout if sonuc.stdout.strip() else "Gizli dizin tespit edilemedi."
        except subprocess.TimeoutExpired:
            return "Hata: FFUF zaman aşımına uğradı."
        except Exception as e:
            logging.error(f"FFUF hatası: {str(e)}")
            return f"FFUF hatası: {str(e)}"

    def nuclei_tara(self, tam_komut, hedefler_verisi):
        try:
            if not os.path.exists(self.nuclei_path):
                return "Hata: nuclei.exe bulunamadı!"

            komut_listesi = shlex.split(tam_komut)
            if komut_listesi[0] in ["./nuclei.exe", "nuclei", "nuclei.exe"]:
                komut_listesi[0] = self.nuclei_path

            if "-u" in komut_listesi:
                idx = komut_listesi.index("-u")
                # Artık -u silmiyoruz, AI'ın ürettiği -u <hedef> kalacak!

            # Hedefleri bir dosyaya yazıyoruz (Stdin problemini önlemek için)
            targets_file = os.path.join(self.proje_dizini, "nuclei_targets.txt")
            with open(targets_file, "w", encoding="utf-8") as f:
                f.write(hedefler_verisi)
                
            # Komuta "-l nuclei_targets.txt" parametresini ekliyoruz
            komut_listesi.extend(["-l", targets_file])

            logging.info(f"Nuclei başlatıldı. Dosyaya yazılan veri boyutu: {len(hedefler_verisi)} bytes")

            if "-duc" not in komut_listesi:
                komut_listesi.append("-duc") # Update check'in asılı kalmasını engelle
                
            process = subprocess.Popen(
                komut_listesi,
                stdin=subprocess.DEVNULL, # Stdin bekleyip asılı kalmasını engelle
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding='utf-8',
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            
            try:
                stdout_data, _ = process.communicate(timeout=self.timeout)
                return stdout_data if stdout_data.strip() else "Zafiyet bulunamadı."
            except subprocess.TimeoutExpired:
                process.kill()
                # Süre dolduğunda o ana kadar bulduğu çıktıları kurtar
                stdout_data, _ = process.communicate()
                logging.error("Nuclei zaman aşımına uğradı ve manuel olarak sonlandırıldı.")
                
                bulgular = stdout_data.strip() if stdout_data else ""
                if bulgular:
                    return f"⏳ Uyarı: Nuclei 15 dakikalık zaman aşımına ulaştı ve durduruldu.\nAncak durdurulana kadar şu zafiyetleri yakaladı:\n\n{bulgular}"
                else:
                    return "Hata: Nuclei taraması 15 dakikayı geçtiği için durduruldu. Bu süre zarfında herhangi bir zafiyet çıktısı üretmedi.\n(Not: Çok fazla hedef dizin olması veya WAF engeli taramayı yavaşlatmış olabilir.)"
                
        except Exception as e:
            logging.error(f"Nuclei hatası: {str(e)}")
            return f"Nuclei hatası: {str(e)}"