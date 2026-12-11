from __future__ import annotations
import json
from .strings import EntityEnum, RoomEnum, EnumMsg
from .Entities import *
from .Room import *
from pathlib import Path

SAVES_FOLDER = Path("saves")

class GameState:
    def __init__(self, dictionary = {}):
        self.player_position: str = RoomEnum.stanza_vuota
        self.coins: int = 6

        self.entities: dict[str, Entity] = {
            # start entities
            EntityEnum.chiave: Chiave(),

            # always present entities
            EntityEnum.cassa: Cassa(),
            EntityEnum.porta: Porta(),
            EntityEnum.leva_rossa: LevaRossa(),
            EntityEnum.leva_gialla: LevaGialla(),
            EntityEnum.leva_blu: LevaBlu(),
            EntityEnum.pulsante: Pulsante(),
            EntityEnum.mercante: Mercante(),
            EntityEnum.scala: Scala(),
            EntityEnum.papiro_1: Papiro1(),
            EntityEnum.papiro_2: Papiro2(),
            EntityEnum.stivaletti: Stivaletti(),
            EntityEnum.vaso_1: Vaso1(),
            EntityEnum.vaso_2: Vaso2(),
            EntityEnum.vaso_3: Vaso3(),
            EntityEnum.vaso_4: Vaso4(),
            EntityEnum.vaso_5: Vaso5(),
            EntityEnum.capitan_uncino: CapitanUncino(),
            EntityEnum.gamba_di_legno: GambaDiLegno(),
            EntityEnum.sgambato: Sgambato(),
            EntityEnum.dadi: Dadi(),
            EntityEnum.gatto: Gatto(),
            EntityEnum.enigma: Enigma(),
            EntityEnum.scritta_muro: ScrittaMuro(),
            EntityEnum.sarcofago: Sarcofago(),
            EntityEnum.porta_dorata: PortaDorata(),
        }

        if "entities" in dictionary:
            # dynamic entities
            self.entities.update({
                EntityEnum.mattone: Mattone(),
                EntityEnum.biglietto: Biglietto(),
                EntityEnum.spada: Spada(),
                EntityEnum.pezzo_affresco: PezzoAffresco(),
                EntityEnum.rubino: Rubino(),
                EntityEnum.pazzo: Pazzo(),
                EntityEnum.chiave_bagno: ChiaveBagno(),
            })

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

        for k, v in dictionary.items():
            if k == "entities":
                present = []
                for name, saved in v.items():
                    if name in [e.value for e in EntityEnum]:
                        present.append(name)
                        for k, v in saved.items():
                            setattr(self.entities[name], k, v)

                self.entities = {key: self.entities[key] for key in present}

            if k == "rooms":
                for name, saved in v.items():
                    if name in [r.value for r in RoomEnum]:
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
        return [obj.name for obj in self.entities.values() if obj.position == EntityEnum.inventario]

    def get_inventory_description(self):
        description = "Lo zaino contiene: "

        for item in self.inventory:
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
            return [{"text": EnumMsg.errore_interagisci}]

        response = self.entities[obj1].interact(self, obj2)
        if response: return response

        if obj2 not in self.entities or self.entities[obj1].position not in [self.player_position, EntityEnum.inventario]:
            return [{"text": EnumMsg.errore_interagisci}]
        
        response = self.entities[obj2].interact(self, obj1)
        if response: return response

        return [{"text": f"'{obj1}' e '{obj2}' non possono essere combinati assieme."}]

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
                if self.rooms[dir_room].visited and room == dir_room.lower():
                    if not visible:
                        return [{"text": f"La {dir_room} a {dir} è serrata, devi trovare un qualche modo per aprirla"}]
                    
                    self.player_position = dir_room
                    return [{"text": f"Vai a {dir} nella {dir_room}."}] + self.rooms[dir_room].describe(self)
                
            return [{"text": EnumMsg.errore_direzione}]
