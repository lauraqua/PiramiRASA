from __future__ import annotations
from dataclasses import dataclass
from dataclasses import dataclass, field
from typing import ClassVar, TYPE_CHECKING, Dict
from .strings import StrEnum, RoomStrings

if TYPE_CHECKING:
    from .GameState import GameState


@dataclass
class Room:
    name: ClassVar[str] = ""
    visited: bool = False
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": "",
        "est": "",
        "sud": "",
        "ovest": ""
    })

    def floor_items(self, gs: GameState) -> str:
        description = "A terra vedi: "

        for entity in gs.entities.values():
            if entity.pickable and entity.visible and entity.position == self.name:
                description += entity.name + ", "

        if description[-2:] == ", ":
            description = description[:-2] + "."

        # check if items have been added
        if description[-1] != ".":
            description = ""

        return description


@dataclass
class StanzaVuota(Room):
    name: ClassVar[str] = RoomStrings.stanza_vuota

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True
            return [{"text": "Ti trovi in una stanza buia e polverosa, nell'oscurità noti un oggetto luccicante e uno ingombrante, sono una chiave e una cassa."}]
            
        stato_cassa = "aperta" if gs.entities[StrEnum.cassa].open else "chiusa"
        return [{"text": f"Ti trovi in una stanza buia e polverosa ed è presente una cassa {stato_cassa}. {self.floor_items(gs)}"}]


@dataclass
class StanzaLeve(Room):
    name: ClassVar[str] = RoomStrings.stanza_leve

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True
            return [{"text": "Ti trovi in una stanza buia, illuminata dai pochi raggi di luce che varcano le strette fessure della botola, davanti a te vedi solo 3 Leve, una a sinistra Rossa, una centrale Blu e una a destra Gialla."}]
        
        return [{"text": ""}]