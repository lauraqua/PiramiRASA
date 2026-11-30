from __future__ import annotations
import json
from .strings import StrEnum
from .Entities import Entity, Chiave, Cassa, Mattone, Porta, Biglietto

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

        for k, v in dictionary.items():
            if k == "entities":
                for name, saved in v.items():
                    if name in self.entities:
                        self.entities[name].__dict__.update(saved)
            else:
                setattr(self, k, v)

    def toJSON(self):
        return json.dumps(self, default=lambda o: o.__dict__)

    @property
    def inventory(self):
        return [obj.name for obj in self.entities.values() if obj.position == StrEnum.inventario]

    def get_description(self, item: str|None):
        if item == None:
            # "Descrizione basata su posizione, stato, ecc"
            return str(self.inventory)

        if item not in self.entities: 
            return "Sicuro di aver scritto correttamente l'oggetto da prendere?"

        return self.entities[item].describe(self)

    def pick_item(self, item: str):
        if item not in self.entities: 
            return "Sicuro di aver scritto correttamente l'oggetto da prendere?"

        return self.entities[item].add_to_inventory()

    def interact(self, obj1: str = "", obj2: str = ""):
        if obj1 not in self.entities:
            return "Non ho capito con quali oggetti vuoi interagire, riprova."

        response = self.entities[obj1].interact(self, obj2)
        if response: return response

        if obj2 not in self.entities:
            return "Non ho capito con quali oggetti vuoi interagire, riprova."
        
        response = self.entities[obj2].interact(self, obj1)
        if response: return response

        return f"'{obj1}' e '{obj2}' non possono essere combinati assieme."
        
