from planes.planes_struct import airplane_manager
from SDR.sdr_dump1090 import Dump1090Feeder
from time import sleep
import os

if __name__ == '__main__':
    manager = airplane_manager()
    feeder = Dump1090Feeder(manager, host=os.getenv('DUMP1090_HOST', 'localhost'), port=30002)
    feeder.start()

    try:
        while True:
            sleep(10)
            print(f"[Main] {len(manager.airplanes)} avion(s) suivis")
    except KeyboardInterrupt:
        feeder.stop()
        print("[Main] Arrêt propre")