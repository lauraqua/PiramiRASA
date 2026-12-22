from __future__ import annotations
import json
from .strings import EntityEnum, RoomEnum, EnumMsg
from .Entities import *
from .Room import *
from pathlib import Path

SAVES_FOLDER = Path("saves")

class GameState:
    def __init__(self, dictionary = {}):
        self.player_position = dictionary.get("player_position", RoomEnum.stanza_vuota)
        self.coins = dictionary.get("coins", 6)
        self.rem_drunk_msg = 0
        self.max_inventory_weight = 10

        # Rooms create entities on first visit; here we only rebuild saved ones
        self.entities: dict[str, Entity] = {}
        for name, saved in dictionary.get("entities", {}).items():
            cls = ENTITY_REGISTRY.get(name)
            
            # entity no longer exists (old save)
            if cls is None:
                continue

            entity = cls()
            for attr, value in saved.items():
                setattr(entity, attr, value)
            self.entities[name] = entity

        self.rooms: dict[str, Room] = {
            RoomEnum.stanza_vuota: StanzaVuota(),
            RoomEnum.stanza_leve: StanzaLeve(),
            RoomEnum.stanza_del_mercante: StanzaDelMercante(),
            RoomEnum.biblioteca: Biblioteca(),
            RoomEnum.stanza_dei_giochi: StanzaDeiGiochi(),
            RoomEnum.stanza_rotonda: StanzaRotonda(),
            RoomEnum.sala_da_bagno: SalaDaBagno(),
            RoomEnum.stanza_dei_gatti: StanzaDeiGatti(),
            RoomEnum.stanza_di_reclusione: StanzaDiReclusione(),
            RoomEnum.stanza_del_sarcofago: StanzaDelSarcofago()
        }
        for name, saved in dictionary.get("rooms", {}).items():
            if name in self.rooms:
                for attr, value in saved.items():
                    setattr(self.rooms[name], attr, value)
                    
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
        return [obj.name for obj in self.entities.values() if obj.position == EntityEnum.inventario]

    def get_inventory_weight(self):
        weight = 0
        for item in self.inventory:
            weight += self.entities[item].weight

        return weight

    def get_remaining_inventory_weight(self):
        return self.max_inventory_weight - self.get_inventory_weight()

    def get_inventory_description(self):
        description = "Lo zaino contiene: "

        for item in self.inventory:
            description += item + ", "

        if description[-2:] == ", ":
            description = description[:-2] + "."

        # check if items have been added
        if description[-1] != ".":
            description = f"Lo zaino è vuoto! (Spazio rimanente: {self.get_remaining_inventory_weight()})"
        else:
            description += f" (Spazio rimanente: {self.get_remaining_inventory_weight()})"

        return [{"text": description}]

    def get_remaining_coins(self):
        if self.coins == 0:
            response = "Non hai più monete."
        elif self.coins == 1:
            response = "Hai 1 moneta."
        else:
            response = f"Hai {self.coins} monete."
        return [{"text": response}]
    
    def get_description(self, item: str|None = None):
        if item == None:
            return self.rooms[self.player_position].describe(self) + self.get_inventory_description() + self.get_remaining_coins()

        if item not in self.entities:
            return [{"text": "Sicuro di aver scritto correttamente l'oggetto da prendere?"}]

        return self.entities[item].describe(self)

    def pick_item(self, item: str):
        if item not in self.entities: 
            return [{"text": "Sicuro di aver scritto correttamente l'oggetto da prendere?"}]

        return self.entities[item].add_to_inventory(self)
    
    def drop_item(self, item: str):
        if item not in self.entities: 
            return [{"text": "Sicuro di aver scritto correttamente l'oggetto da lasciare?"}]

        return self.entities[item].drop(self.player_position)

    def interact(self, obj1: str = "", obj2: str = ""):
        if obj1 not in self.entities or self.entities[obj1].position not in [self.player_position, EntityEnum.inventario]:
            obj1 = None
        
        if obj2 not in self.entities or self.entities[obj2].position not in [self.player_position, EntityEnum.inventario]:
            obj2 = None

        if not obj1 and not obj2:
            return [{"text": EnumMsg.errore_interagisci}]

        if obj1:
            response = self.entities[obj1].interact(self, obj2)
            if response != [{"text": EnumMsg.interazione_mancante.format(obj1, obj2)}]: return response
        if obj2:
            response = self.entities[obj2].interact(self, obj1)
            if response != [{"text": EnumMsg.interazione_mancante.format(obj2, obj1)}]: return response

        return [{"text": EnumMsg.interazione_mancante.format(obj1, obj2)}]

    def move(self, direction: str = "", room: str = ""):
        if not direction and not room:
            return [{"text": EnumMsg.errore_direzione}]
        elif direction and direction not in ["nord", "est", "sud", "ovest"]:
            return [{"text": EnumMsg.errore_direzione}]
        elif room and room not in [r.value.lower() for r in RoomEnum]:
            return [{"text": EnumMsg.errore_direzione}]
        elif direction:
            dst_room = self.rooms[self.player_position].directions[direction]
            if room and room != dst_room[0].lower():
                return [{"text": EnumMsg.errore_direzione}]
                
            if not dst_room[0]:
                return [{"text": "In quella direzione non vedo porte, vuoi provare ad attraversare i muri come i fantasmi?"}]
            
            if dst_room[1] == False:
                if room:
                    return [{"text": f"La {dir_room} a {direction} è serrata, devi trovare un qualche modo per aprirla"}]
                return [{"text": f"La porta a {direction} è serrata, devi trovare un qualche modo per aprirla"}]

            self.player_position = dst_room[0]
            if room:
                return [{"text": f"Vai a {direction} nella {dst_room[0]}."}] + self.rooms[dst_room[0]].describe(self)
            return [{"text": f"Vai a {direction}."}] + self.rooms[dst_room[0]].describe(self)
        elif room:
            for dir, (dir_room, visible) in self.rooms[self.player_position].directions.items():
                if dir_room in self.rooms and self.rooms[dir_room].visited and room == dir_room.lower():
                    if not visible:
                        return [{"text": f"La {dir_room} a {dir} è serrata, devi trovare un qualche modo per aprirla"}]
                    
                    self.player_position = dir_room
                    return [{"text": f"Vai a {dir} nella {dir_room}."}] + self.rooms[dir_room].describe(self)
                
            return [{"text": EnumMsg.errore_direzione}]
