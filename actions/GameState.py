from __future__ import annotations
import json
from .strings import StrEnum, RoomStrings, EnumMsg
from .Entities import *
from .Room import *
from pathlib import Path

SAVES_FOLDER = Path("saves")

class GameState:
    def __init__(self, dictionary = {}):
        self.player_position: str = RoomStrings.stanza_vuota

        self.entities: dict[str, Entity] = {
            StrEnum.chiave: Chiave(),
            StrEnum.cassa: Cassa(),
            StrEnum.mattone: Mattone(),
            StrEnum.porta: Porta(),
            StrEnum.biglietto: Biglietto(),
            StrEnum.leva_rossa: LevaRossa(),
            StrEnum.leva_gialla: LevaGialla(),
            StrEnum.leva_blu: LevaBlu(),
            StrEnum.spada: Spada(),
            StrEnum.pulsante: Pulsante(),
        }

        self.rooms: dict[str, Room] = {
            RoomStrings.stanza_vuota: StanzaVuota(),
            RoomStrings.stanza_leve: StanzaLeve(),
            RoomStrings.stanza_del_mercante: StanzaDelMercante(),
            RoomStrings.biblioteca: Biblioteca(),
            RoomStrings.stanza_dei_giochi: StanzaDeiGiochi(),
            RoomStrings.stanza_rotonda: StanzaRotonda(),
            RoomStrings.sala_da_bagno: SalaDaBagno(),
            RoomStrings.stanza_dei_gatti: StanzaDeiGatti(),
            RoomStrings.stanza_di_reclusione: StanzaDiReclusione(),
            RoomStrings.stanza_del_sarcofago: StanzaDelSarcofago()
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

    def reset(self):
        self.__init__()

    def save(self, sender_id: str, save_name: str):
        if not SAVES_FOLDER.exists():
            SAVES_FOLDER.mkdir()

        user_folder = SAVES_FOLDER / sender_id

        if not user_folder.exists():
            user_folder.mkdir()

        gs_json = self.toJSON()

        with open(user_folder / f"{save_name}.json", "w") as f:
            f.write(gs_json)
        
    def load(sender_id: str, save_name: str) -> GameState:
        save_path = SAVES_FOLDER / sender_id / f"{save_name}.json"
        if not save_path.exists():
            gs = GameState()
            gs.save(sender_id, save_name)
            return gs

        with open(save_path, "r") as f:
            return GameState(json.load(f))
        
    def save_exists(self, sender_id: str, save_name: str) -> bool:
        save_path = SAVES_FOLDER / sender_id / f"{save_name}.json"
        return save_path.exists()

    @property
    def inventory(self):
        return [obj.name for obj in self.entities.values() if obj.position == StrEnum.inventario]

    def get_inventory_description(self):
        description = "Lo zaino contiene: "

        for item in self.inventory:
            if self.entities[item].visible:
                description += item + ", "

        if description[-2:] == ", ":
            description = description[:-2] + "."

        # check if items have been added
        if description[-1] != ".":
            description = "Lo zaino è vuoto!"

        return description
    
    def get_description(self, item: str|None = None):
        if item == None:
            return self.rooms[self.player_position].describe(self) + [{"text": self.get_inventory_description()}]

        if item not in self.entities or not self.entities[item].visible:
            return [{"text": "Sicuro di aver scritto correttamente l'oggetto da prendere?"}]

        return self.entities[item].describe(self)

    def pick_item(self, item: str):
        if item not in self.entities: 
            return [{"text": "Sicuro di aver scritto correttamente l'oggetto da prendere?"}]

        return self.entities[item].add_to_inventory()
    
    def drop_item(self, item: str):
        if item not in self.entities: 
            return [{"text": "Sicuro di aver scritto correttamente l'oggetto da lasciare?"}]

        return self.entities[item].drop(self.player_position)

    def interact(self, obj1: str = "", obj2: str = ""):
        if obj1 not in self.entities or self.entities[obj1].position not in [self.player_position, StrEnum.inventario] or not self.entities[obj1].visible:
            return [{"text": EnumMsg.errore_interagisci}]

        response = self.entities[obj1].interact(self, obj2)
        if response: return response

        if obj2 not in self.entities or self.entities[obj1].position not in [self.player_position, StrEnum.inventario] or not self.entities[obj2].visible:
            return [{"text": EnumMsg.errore_interagisci}]
        
        response = self.entities[obj2].interact(self, obj1)
        if response: return response

        return [{"text": f"'{obj1}' e '{obj2}' non possono essere combinati assieme."}]

    def move(self, direction: str = ""):
        if direction not in ["nord", "est", "sud", "ovest"]:
            return [{"text": EnumMsg.errore_direzione}]

        dst_room = self.rooms[self.player_position].directions[direction]
        if dst_room[0] == "":
            return [{"text": "In quella direzione non vedo porte, vuoi provare ad attraversare i muri come i fantasmi?"}]
        
        if dst_room[1] == False:
            return [{"text": f"La porta a {direction} è serrata, devi trovare un qualche modo per aprirla"}]

        self.player_position = dst_room[0]
        return [{"text": f"Vai a {direction}."}] + self.rooms[dst_room[0]].describe(self)
        
