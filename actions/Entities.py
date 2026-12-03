from __future__ import annotations
from dataclasses import dataclass
from typing import ClassVar, TYPE_CHECKING
from .strings import StrEnum, RoomStrings

if TYPE_CHECKING:
    from .GameState import GameState


@dataclass
class Entity:
    name: ClassVar[str] = ""
    pickable: bool = False
    visible: bool = True
    position: str = ""

    def describe(self, gs: GameState) -> str: return ""

    def remove(self):
        self.visible = False
        self.position = ""

    def add_to_inventory(self):
        if not self.visible:
            return "Sicuro di aver scritto correttamente l'oggetto da prendere?"
        if not self.pickable:
            return f"Non puoi prendere {self.name}"

        if self.position == StrEnum.inventario:
            return f"Hai già {self.name} nell'inventario."
        
        self.position = StrEnum.inventario
        return f"Hai raccolto {self.name}, ora è nel tuo inventario."

    def interact(self, gs: GameState, entity: str|None) -> str|None: return None


@dataclass
class Chiave(Entity):
    name: ClassVar[str] = StrEnum.chiave
    pickable: bool = True
    position: str = RoomStrings.stanza_vuota

    def describe(self, gs: GameState) -> str:
        if self.position == StrEnum.inventario:
            return "Una chiave luccicante."
        else:
            return "Una chiave luccicante si trova a terra al centro della stanza."


@dataclass
class Cassa(Entity):
    name: ClassVar[str] = StrEnum.cassa
    position: str = RoomStrings.stanza_vuota
    open: bool = False

    def describe(self, gs: GameState) -> str:
        if self.open:
            return "Una cassa aperta."
        else:
            return "È chiusa da un robusto lucchetto. Ti serve qualcosa per aprirla."

        
    def apri_cassa(self, gs: GameState):
        if not self.visible:
            return f"Non c'è nessuna {self.name}!"
        
        if self.open:
            return f"La {self.name} è stata già aperta!"
        
        return "È chiusa da un robusto lucchetto. Ti serve qualcosa per aprirla." 

    def apri_cassa_chiave(self, gs: GameState):
        if not self.visible:
            return f"Non c'è nessuna {self.name}!"
        
        if self.open:
            return f"La {self.name} è stata già aperta!"
        
        if gs.entities[StrEnum.chiave].position != StrEnum.inventario:
            return f"Quale {StrEnum.chiave}?"

        self.open = True
        gs.entities[StrEnum.biglietto].visible = True
        gs.entities[StrEnum.mattone].visible = True
        gs.entities[StrEnum.chiave].remove()

        return "La chiave entra perfettamente nella serratura del lucchetto. La giri e la cassa si apre: all'interno trovi un biglietto e un mattone!"

    def interact(self, gs: GameState, entity: str|None) -> str:
        if not entity:
            return self.apri_cassa(gs)

        if entity == StrEnum.chiave:
            return self.apri_cassa_chiave(gs)

        return None


@dataclass
class Mattone(Entity):
    name: ClassVar[str] = StrEnum.mattone
    visible: bool = False
    pickable: bool = True
    position: str = RoomStrings.stanza_vuota

    def describe(self, gs: GameState) -> str:
        return "Un mattone."


@dataclass
class Biglietto(Entity):
    name: ClassVar[str] = StrEnum.biglietto
    visible: bool = False
    pickable: bool = True
    position: str = RoomStrings.stanza_vuota

    def describe(self, gs: GameState) -> str:
        return "Leggi il biglietto: 'Lancia il mattone sulla porta'."

    
    def leggi_biglietto(self, gs: GameState):
        if self.position != StrEnum.inventario:
            return f"Quale {self.name}?"

        return "Leggi il biglietto: 'Lancia il mattone sulla porta'"


    def interact(self, gs: GameState, entity: str|None) -> str:
        if self.position != StrEnum.inventario:
            return f"Quale {self.name}?"

        return "Leggi il biglietto: 'Lancia il mattone sulla porta'"
    

@dataclass
class Porta(Entity):
    name: ClassVar[str] = StrEnum.porta
    position: str = RoomStrings.stanza_vuota
    open: bool = False

    def describe(self, gs: GameState) -> str:
        if self.open:
            return "Porta aperta."
        else:
            return "Una porta decisamente datata e malridotta, ma non abbastanza per abbatterla a mano."


    def apri_porta(self, gs: GameState):
        if not self.visible:
            return f"Non c'è nessuna {self.name}!"

        if self.open:
            return f"La {self.name} è stata già aperta!"
        
        return "Provi a spingerla, ma non si muove di un millimetro."


    def apri_porta_chiave(self, gs: GameState):
        if not self.visible:
            return f"Non c'è nessuna {self.name}!"
        
        if self.open:
            return f"La {self.name} è stata già aperta!"
        
        if gs.entities[StrEnum.chiave].position != StrEnum.inventario:
            return f"Quale {StrEnum.chiave}?"
        
        return "La chiave è troppo piccola per l'ingombrante serratura della porta."


    def apri_porta_mattone(self, gs: GameState):
        if not self.visible:
            return f"Non c'è nessuna {self.name}!"

        if self.open:
            return f"La {self.name} è stata già aperta!"
        
        if gs.entities[StrEnum.mattone].position != StrEnum.inventario:
            return f"Quale {StrEnum.mattone}?"
        
        self.open = True
        gs.entities[StrEnum.mattone].remove()
        gs.rooms[RoomStrings.stanza_vuota].directions["nord"] = RoomStrings.stanza_leve
        
        return "Carichi con tutta la forza che hai e lanci il mattone contro la porta. Il legno cede e la porta si apre!"

    
    def interact(self, gs: GameState, entity: str|None) -> str:
        if not entity:
            return self.apri_porta(gs)

        if entity == StrEnum.chiave:
            return self.apri_porta_chiave(gs)
        elif entity == StrEnum.mattone:
            return self.apri_porta_mattone(gs)

        return None
