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
        "nord": ("", False),
        "est": ("", False),
        "sud": ("", False),
        "ovest": ("", False)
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
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": (RoomStrings.stanza_leve, False),
        "est": ("", False),
        "sud": ("", False),
        "ovest": ("", False)
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True
            return [{"text": "Ti trovi in una stanza buia e polverosa, nell'oscurità noti un oggetto luccicante e uno ingombrante, sono una chiave e una cassa."}]
            
        stato_cassa = "aperta" if gs.entities[StrEnum.cassa].open else "chiusa"
        return [{"text": f"Ti trovi in una stanza buia e polverosa ed è presente una cassa {stato_cassa}. {self.floor_items(gs)}"}]


@dataclass
class StanzaLeve(Room):
    name: ClassVar[str] = RoomStrings.stanza_leve
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": (RoomStrings.stanza_rotonda, False),
        "est": (RoomStrings.biblioteca, False),
        "sud": (RoomStrings.stanza_vuota, True),
        "ovest": (RoomStrings.stanza_del_mercante, False)
    })

    def describe(self, gs: GameState) -> str:
        gs.rooms[RoomStrings.stanza_rotonda].directions["nord"][1] = True
        gs.rooms[RoomStrings.stanza_rotonda].directions["sud"][1] = True
        gs.rooms[RoomStrings.stanza_rotonda].directions["est"][1] = False
        gs.rooms[RoomStrings.stanza_rotonda].directions["ovest"][1] = False

        if not self.visited:
            self.visited = True
            return [{"text": "Ti trovi nella polverosa stanza delle leve, completamente vuota se non fosse per le 3 Leve che vedi di fronte a te, una a sinistra Rossa, una centrale Blu e una a destra Gialla."}]
        
        return [{"text": "Una stanza vuota con 3 leve: una Leva Rossa, una Leva Blu e una Leva Gialla"}]


@dataclass
class StanzaDelMercante(Room):
    name: ClassVar[str] = RoomStrings.stanza_del_mercante
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": ("", False),
        "est": (RoomStrings.stanza_leve, True),
        "sud": ("", False),
        "ovest": ("", False)
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True
            return [{"text": "Vedi una mummia che ti fissa dritto negli occhi… cioè fissa è un parolone, ha solo un occhio che tra l'altro è un rubino. Ma tralasciando i dettagli, lui è un mercante e davanti a sé ha un tavolo con vari oggetti appoggiati e davanti a loro dei prezzi."}, {"photo": "https://raw.githubusercontent.com/lauraqua/PiramiRASA/main/media/image/mummia.jpeg"}]
        
        return [{"text": "Vedi una mummia con davanti a sé un tavolo adibito a bancarella con in vendita alcuni oggetti."}]


@dataclass
class Biblioteca(Room):
    name: ClassVar[str] = RoomStrings.biblioteca
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": ("", False),
        "est": ("", False),
        "sud": ("", False),
        "ovest": (RoomStrings.stanza_leve, True)
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True
            return [{"text": "Sulla destra vedi un'enorme libreria grande tutta la parete e guardando bene sembra che ci sia qualcosa sopra di essa, alla tua sinistra, invece, vedi 5 vasi in fila, chissà cosa contengono?"}]
        
        return [{"text": "Una stanza con un'enorme libreria con qualcosa sulla cima e 5 vasi."}]

    
@dataclass
class StanzaDeiGiochi(Room):
    name: ClassVar[str] = RoomStrings.stanza_dei_giochi
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": ("", False),
        "est": ("", False),
        "sud": ("", False),
        "ovest": ("", False)
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True
            return [{"text": ""}]
        
        return [{"text": ""}]


@dataclass
class StanzaRotonda(Room):
    name: ClassVar[str] = RoomStrings.stanza_rotonda
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": (RoomStrings.stanza_del_sarcofago, True),
        "est": (RoomStrings.sala_da_bagno, False),
        "sud": (RoomStrings.stanza_leve, True),
        "ovest": (RoomStrings.stanza_dei_gatti, False)
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True
            return [{"text": "Ti trovi in una stanza rotonda, quasi vuota se non fosse per un vecchio pulsante rosso al centro. Noti due porte, una all'opposto dell'altra e che il pavimento sembra non essere fissato alle pareti ma solo appoggiato."}]
        
        return [{"text": "Una sala circolare con al centro un pulsante rosso e due porte una opposta all'altra."}]


@dataclass
class SalaDaBagno(Room):
    name: ClassVar[str] = RoomStrings.sala_da_bagno
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": ("", False),
        "est": ("", False),
        "sud": ("", False),
        "ovest": (RoomStrings.stanza_dei_giochi, True)
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True
            return [{"text": ""}]
        
        return [{"text": ""}]


@dataclass
class StanzaDeiGatti(Room):
    name: ClassVar[str] = RoomStrings.stanza_dei_gatti
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": (RoomStrings.stanza_di_reclusione, False),
        "est": (RoomStrings.stanza_rotonda, True),
        "sud": (RoomStrings.stanza_leve, True),
        "ovest": ("", False)
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True
            return [{"text": ""}]
        
        return [{"text": ""}]


@dataclass
class StanzaDiReclusione(Room):
    name: ClassVar[str] = RoomStrings.stanza_di_reclusione
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": ("", False),
        "est": ("", False),
        "sud": ("", False),
        "ovest": ("", False)
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True
            return [{"text": ""}]
        
        return [{"text": ""}]


@dataclass
class StanzaDelSarcofago(Room):
    name: ClassVar[str] = RoomStrings.stanza_del_sarcofago
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": ("", False),
        "est": ("", False),
        "sud": (RoomStrings.stanza_rotonda, False),
        "ovest": ("", False)
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True
            return [{"text": ""}]
        
        return [{"text": ""}]