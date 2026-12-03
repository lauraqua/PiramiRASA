from __future__ import annotations
import json
from .strings import StrEnum, RoomStrings, EnumMsg
from .Entities import Entity, Chiave, Cassa, Mattone, Porta, Biglietto
from .Room import Room, StanzaVuota, StanzaLeve

class GameState:
    def __init__(self, dictionary = {}):
        # "room1"
        self.player_position: str = ""

        self.entities: dict[str, Entity] = {
            StrEnum.chiave: Chiave(),
            StrEnum.cassa: Cassa(),
            StrEnum.mattone: Mattone(),
            StrEnum.porta: Porta(),
            StrEnum.biglietto: Biglietto()
        }

        self.rooms: dict[str, Room] = {
            RoomStrings.stanza_vuota: StanzaVuota(),
            RoomStrings.stanza_leve: StanzaLeve(),
        }

        for k, v in dictionary.items():
            if k == "entities":
                for name, saved in v.items():
                    if name in self.entities:
                        for k, v in saved.items():
                            setattr(self.entities[name], k, v)

            if k == "rooms":
                for name, saved in v.items():
                    if name in self.rooms:
                        for k, v in saved.items():
                            setattr(self.rooms[name], k, v)
            else:
                setattr(self, k, v)

    def toJSON(self):
        return json.dumps(self, default=lambda o: o.__dict__)

    def isGameStarted(self):
        return self.player_position != ""

    @property
    def inventory(self):
        return [obj.name for obj in self.entities.values() if obj.position == StrEnum.inventario]

    def get_description(self, item: str|None):
        if item == None:
            return self.rooms[self.player_position].describe(self) + [{"text": str(self.inventory)}]

        if item not in self.entities: 
            return [{"text": "Sicuro di aver scritto correttamente l'oggetto da prendere?"}]

        return self.entities[item].describe(self)

    def pick_item(self, item: str):
        if item not in self.entities: 
            return [{"text": "Sicuro di aver scritto correttamente l'oggetto da prendere?"}]

        return self.entities[item].add_to_inventory()

    def interact(self, obj1: str = "", obj2: str = ""):
        if obj1 not in self.entities:
            return [{"text": EnumMsg.errore_interagisci}]

        response = self.entities[obj1].interact(self, obj2)
        if response: return response

        if obj2 not in self.entities:
            return [{"text": EnumMsg.errore_interagisci}]
        
        response = self.entities[obj2].interact(self, obj1)
        if response: return response

        return [{"text": f"'{obj1}' e '{obj2}' non possono essere combinati assieme."}]

    def move(self, direction: str = ""):
        if self.player_position == "":
            self.player_position = RoomStrings.stanza_vuota
            return self.rooms[RoomStrings.stanza_vuota].describe(self)

        if direction not in ["nord", "est", "sud", "ovest"]:
            return [{"text": EnumMsg.errore_direzione}]

        dst_room = self.rooms[self.player_position].directions[direction]
        if dst_room == "":
            return [{"text": "In quella direzione non vedo porte, vuoi provare ad attraversare i muri come i fantasmi?"}]

        self.player_position = dst_room
        return [{"text": f"Vai a {direction}."}] + self.rooms[dst_room].describe(self)
        
