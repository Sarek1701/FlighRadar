from planes.planes_struct import airplane_manager
from SDR.sdr_dump1090 import Dump1090Feeder
from cli_table import build_table
from rich.console import Console
from rich.live import Live
from logging.handlers import RotatingFileHandler
import logging

from time import sleep
import os


handler = RotatingFileHandler("server.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8")
logging.basicConfig(level=logging.DEBUG, handlers=[handler], format="%(asctime)s %(levelname)s [%(name)s] %(message)s")
log = logging.getLogger(__name__)

MAX_AGE = 60 # secondes

if __name__ == '__main__':
    manager = airplane_manager()
    feeder = Dump1090Feeder(manager, host=os.getenv('DUMP1090_HOST', 'localhost'), port=30002)
    feeder.start()
    log.info("Connecté à %s:%s", os.getenv('DUMP1090_HOST', 'localhost'), 30002)
    console = Console()

    def render():
        return build_table(manager, console.width, max(console.height - 2, 1))

    try:
        with Live(render(), console=console, screen=True, auto_refresh=False) as live:
            while True:
                sleep(1)
                manager.purge_old(MAX_AGE)
                live.update(render(), refresh=True)
                log.info(f"{len(manager.airplanes)} avion(s) suivis")
    except KeyboardInterrupt:
        log.info("[Main] Arrêt du suivi")
        feeder.stop()