import asyncio
import subprocess
import os

class ScannerEngine:
    def __init__(self):
        # Araçların yolları (Mevcut exe'ler kullanılıyor, yeni eklenecekler için yol belirtilmeli)
        self.nmap_path = "nmap" # Nmap sistem PATH'inde olmalı
        self.subfinder_path = r"..\subfinder.exe"
        self.katana_path = r"..\katana.exe"
        self.ffuf_path = r"..\ffuf.exe"
        self.nuclei_path = r"..\nuclei.exe"
        
        # Eklenen yeni araçların yolları (Sistemde kurulu oldukları varsayılıyor)
        self.whatweb_path = "whatweb" 
        self.nikto_path = "nikto"
        # Subjack Windows'ta doğrudan çalışmayabilir, Go kurulu ise `go run` ile çalıştırılabilir veya WSL gerekebilir.
        # Şimdilik placeholder komutlar bırakılacak.

    async def _run_command_async(self, command: str, queue: asyncio.Queue = None, prefix: str = ""):
        """Komutu asenkron çalıştırır ve çıktıları kuyruğa anlık iletir (WebSocket için)."""
        if queue:
            await queue.put(f"[{prefix}] Komut başlatılıyor: {command}\n")

        # Windows'ta subprocess.PIPE ile async okuma yapabilmek için asyncio.create_subprocess_shell kullanılır.
        process = await asyncio.create_subprocess_shell(
            command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT
        )

        full_output = []
        while True:
            line = await process.stdout.readline()
            if not line:
                break
            
            # Satırı decode et (UnicodeDecodeError almamak için replace veya ignore)
            decoded_line = line.decode('utf-8', errors='replace').strip()
            
            if decoded_line:
                full_output.append(decoded_line)
                if queue:
                    await queue.put(f"[{prefix}] {decoded_line}\n")

        await process.wait()
        
        if queue:
            await queue.put(f"[{prefix}] İşlem tamamlandı. (Çıkış Kodu: {process.returncode})\n")
            
        return "\n".join(full_output)

    async def scan_subfinder(self, target: str, queue: asyncio.Queue = None):
        cmd = f"{self.subfinder_path} -d {target} -silent"
        return await self._run_command_async(cmd, queue, "SUBFINDER")

    async def scan_nmap(self, target: str, queue: asyncio.Queue = None):
        cmd = f"{self.nmap_path} -sV -sC -F -T4 {target}"
        return await self._run_command_async(cmd, queue, "NMAP")

    async def scan_whatweb(self, target: str, queue: asyncio.Queue = None):
        url = target if target.startswith("http") else f"https://{target}"
        cmd = f"{self.whatweb_path} {url}"
        return await self._run_command_async(cmd, queue, "WHATWEB")

    async def scan_katana(self, target_url: str, queue: asyncio.Queue = None):
        cmd = f"{self.katana_path} -u {target_url} -silent -nc -jc -d 3"
        return await self._run_command_async(cmd, queue, "KATANA")

    async def scan_ffuf(self, target_url: str, wordlist: str = r"..\wordlist.txt", queue: asyncio.Queue = None):
        cmd = f"{self.ffuf_path} -u {target_url}/FUZZ -w {wordlist} -mc 200,301,302,403 -c -t 50"
        return await self._run_command_async(cmd, queue, "FFUF")

    async def scan_nuclei(self, command: str, target_list_file: str = None, queue: asyncio.Queue = None):
        # Nuclei komutu AI tarafından üretilecek, ancak güvenlik için temizlenmiş olmalı.
        # AI engine tarafından üretilen komut kullanılacak.
        return await self._run_command_async(command, queue, "NUCLEI")
