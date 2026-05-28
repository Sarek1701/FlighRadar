
from ADSB_random import generate_adsb_frame
from enum import Enum

class ADSB_Capability(Enum):
    LEVEL1=0
    RESERVED1=1
    RESERVED2=2
    RESERVED3=3
    LEVEL2_GROUND=4
    LEVEL2_AIRBORNE=5
    LEVEL2_AIR_GND=6
    DOWNLINK0=7

class ADSB_typeCode(Enum):
    AIRCRAFT_IDENTIFICATION1=1
    AIRCRAFT_IDENTIFICATION2=2
    AIRCRAFT_IDENTIFICATION3=3
    AIRCRAFT_IDENTIFICATION4=4
    SURFACE_POSITION1=5
    SURFACE_POSITION2=6
    SURFACE_POSITION3=7
    SURFACE_POSITION4=8
    AIRBORNE_POSITION_BARO_1=9
    AIRBORNE_POSITION_BARO_2=10
    AIRBORNE_POSITION_BARO_3=11
    AIRBORNE_POSITION_BARO_4=12
    AIRBORNE_POSITION_BARO_5=13
    AIRBORNE_POSITION_BARO_6=14
    AIRBORNE_POSITION_BARO_7=15
    AIRBORNE_POSITION_BARO_8=16
    AIRBORNE_POSITION_BARO_9=17
    AIRBORNE_POSITION_BARO_10=18
    AIRBORNE_VELOCITY=19
    AIRBORNE_POSITION_GNSS_1=20
    AIRBORNE_POSITION_GNSS_2=21
    AIRBORNE_POSITION_GNSS_3=22
    RESERVED1=23
    RESERVED2=24
    RESERVED3=25
    RESERVED4=26
    RESERVED5=27
    AIRCRAFT_STATUS=28
    TARGET_STATE_AND_STATUS=29
    RESERVED6=30
    AIRCRAFT_OPERATION_STATUS=31

class ADSB_CATEGORY(Enum):
    RESERVED1=0
    NO_INFORMATION=1
    EMERGENCY_VEHICLE=21
    SERVICE_VEHICLE=22
    GROUND_OBSTRUCTION=23
    RESERVED2=24
    RESERVED3=25
    RESERVED4=26
    RESERVED5=27
    GLIDER=31
    LIGHTER_THAN_AIR=32
    PARACHUTIST=33
    ULTRA_LIGHT=34
    RESERVED6=35
    UNMANNED_AERIAL_VEHICLE=36
    SPACE_VEHICLE=37
    LIGHT = 41
    MEDIUM1 = 42
    MEDIUM2 = 43
    HIGH_VORTEX_LARGE = 44
    HEAVY = 45
    HIGHLY_MANUV = 46
    ROTORCRAFT = 47
    

class ADSB_AIRCRAFT_IDENTIFICATION:
        def __init__(self, message: bytes):
            self.message = message
            self.__type_code = ADSB_typeCode((message[0] >> 3) & 0x1F)
            self.__CA = message[0] & 0x07
            if self.__type_code == ADSB_typeCode.AIRCRAFT_IDENTIFICATION1:
                self.category = ADSB_CATEGORY(0)
            elif self.__CA == 0:
                self.category = ADSB_CATEGORY(1)
            else:
                try:
                    self.category = ADSB_CATEGORY(self.__type_code.value*10 + self.__CA)
                except ValueError:
                    self.category = ADSB_CATEGORY(1)
            
            character_bytes = int.from_bytes(message[1:], byteorder='big')
            total_bits = 48

            # Extraction des groupes de 6 bits
            groups: list[int] = []

            for shift in range(total_bits - 6, -1, -6):
                groups.append((character_bytes >> shift) & 0x3F)                  

            character_mapping = "#ABCDEFGHIJKLMNOPQRSTUVWXYZ##### ###############0123456789######"
            self.callsign = "".join(character_mapping[c] for c in groups).replace("#", " ").strip()
            
        def __str__(self):
            return f"Category: {self.category.name}, Callsign: {self.callsign}"
        def __repr__(self) -> str:
            return self.__str__()
           

class ADSB_message():
    def __init__(self, message: bytes) -> None:
        self.message = message
        self.type_code = ADSB_typeCode((message[0] >> 3) & 0x1F)
        if self.type_code in [ADSB_typeCode.AIRCRAFT_IDENTIFICATION1, ADSB_typeCode.AIRCRAFT_IDENTIFICATION2, ADSB_typeCode.AIRCRAFT_IDENTIFICATION3, ADSB_typeCode.AIRCRAFT_IDENTIFICATION4]:
            self.data = ADSB_AIRCRAFT_IDENTIFICATION(message)
        else:
            self.data = message[1:]
        
    def __str__(self) -> str:
        return f"Type Code: {self.type_code.name}, Data: {self.data}"
    
    def __repr__(self) -> str:
        return self.__str__()

class ADSB_frame:
    def __init__(self, frame: bytes):
        self.frame = frame
        self.DF = (frame[0] >> 3) & 0x1F
        self.CA = ADSB_Capability(frame[0] & 0x07)
        self.ICAO = (frame[1] << 16) | (frame[2] << 8) | frame[3]
        self.raw_message = frame[4:11]
        self.crc = frame[11:14]
        self.message = ADSB_message(self.raw_message)
    
    def __str__(self):
        return f"DF: {self.DF}, CA: {self.CA.name}, ICAO: {self.ICAO:06X}, Message: {self.message}, CRC: {self.crc.hex().upper()}"
    
    def __repr__(self) -> str:
        return self.__str__()
    









def main():
    print("FlightRadar started")

    samples = [generate_adsb_frame() for _ in range(20)]
    for sample in samples:
        frame = ADSB_frame(sample)
        print(frame)

if __name__ == "__main__":
    main()
