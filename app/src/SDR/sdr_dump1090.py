import socket
import threading
import time
from planes.planes_struct import airplane_manager
from ADSB.ADSB_struct import ADSB_frame
import logging
import asyncio
from time import gmtime
from calendar import timegm

log = logging.getLogger(__name__)

class Dump1090Feeder:
    def __init__(self, manager: airplane_manager, host='localhost', port=30002):
        self.manager = manager
        self.host = host
        self.port = port
        self._running = False
        self._thread = None

    def _parse_avr_line(self, line: str) -> bytes | None:
        """Extrait les octets bruts d'une ligne AVR format *HEXDATA;"""
        line = line.strip()
        if line.startswith('*') and line.endswith(';'):
            try:
                return bytes.fromhex(line[1:-1])
            except ValueError:
                return None
        return None

    def _feed_loop(self):
        while self._running:
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                    sock.connect((self.host, self.port))
                    log.info(f"[Feeder] Connecté à dump1090 {self.host}:{self.port}")
                    buffer = ''
                    while self._running:
                        chunk = sock.recv(1024).decode('ascii', errors='ignore')
                        if not chunk:
                            log.info("[Feeder] Connexion fermée par dump1090")
                            break
                        buffer += chunk
                        while '\n' in buffer:
                            line, buffer = buffer.split('\n', 1)
                            raw = self._parse_avr_line(line)
                            if raw is None:
                                continue
                            try:
                                frame = ADSB_frame(raw)
                                self.manager.update_from_adsb_frame(frame)
                            except Exception as e:
                                log.error(f"[Feeder] Erreur décodage : {e} — trame : {raw.hex()}")
            except ConnectionRefusedError:
                log.info(f"[Feeder] dump1090 non disponible, nouvelle tentative dans 5s...")
                time.sleep(5)
            except Exception as e:
                log.error(f"[Feeder] Erreur inattendue : {e}, reconnexion dans 5s...")
                time.sleep(5)

    def start(self):
        self._running = True
        self._thread = threading.Thread(target=self._feed_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=3)


class Dump1090Feeder_async:
    def __init__(self, manager: airplane_manager, host='localhost', port=30002):
        self.manager = manager
        self.host = host
        self.port = port
        self._task: asyncio.Task | None = None

    def _parse_avr_line(self, line: str) -> bytes | None:
        """Extrait les octets bruts d'une ligne AVR format *HEXDATA;"""
        line = line.strip()
        if line.startswith('*') and line.endswith(';'):
            try:
                return bytes.fromhex(line[1:-1])
            except ValueError:
                return None
        return None

    async def _feed_loop(self):
        while True:
            try:
                reader, _ = await asyncio.open_connection(self.host, self.port)
                log.info(f"[Feeder] Connecté à dump1090 {self.host}:{self.port}")
                buffer = ''
                last_purge = gmtime()
                while True:
                    current_time = gmtime()
                    time_diff = timegm(current_time) - timegm(last_purge)                 
                    if time_diff > 5:
                        last_purge = gmtime()
                        self.manager.purge_old(20)
                    chunk = await reader.read(1024)
                    if not chunk:
                        log.info("[Feeder] Connexion fermée par dump1090")
                        break
                    buffer += chunk.decode('ascii', errors='ignore')
                    while '\n' in buffer:
                        line, buffer = buffer.split('\n', 1)
                        raw = self._parse_avr_line(line)
                        if raw is None:
                            continue
                        try:
                            frame = ADSB_frame(raw)
                            self.manager.update_from_adsb_frame(frame)
                        except Exception as e:
                            log.error(f"[Feeder] Erreur décodage : {e} — trame : {raw.hex()}")
            except ConnectionRefusedError:
                log.info(f"[Feeder] dump1090 non disponible, nouvelle tentative dans 5s...")
                await asyncio.sleep(5)
            except Exception as e:
                log.error(f"[Feeder] Erreur inattendue : {e}, reconnexion dans 5s...")
                await asyncio.sleep(5)

    def start(self) -> None:
        self._task = asyncio.create_task(self._feed_loop())

    def stop(self) -> None:
        if self._task:
            self._task.cancel()