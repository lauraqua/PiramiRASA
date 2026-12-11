from __future__ import annotations
from dataclasses import dataclass
from typing import ClassVar, TYPE_CHECKING
from .strings import EntityEnum, RoomEnum

if TYPE_CHECKING:
    from .GameState import GameState

@dataclass
class Entity:
    name: ClassVar[str] = ""
    pickable: bool = False
    position: str = ""
    interacted: bool = False

    def describe(self, gs: GameState) -> list[dict[str, str]]: return [{"": ""}]

    def add_to_inventory(self):
        if not self.pickable:
            return [{"text": f"Non puoi prendere {self.name}"}]

        if self.position == EntityEnum.inventario:
            return [{"text": f"Hai già {self.name} nell'inventario."}]
        
        self.position = EntityEnum.inventario
        return [{"text": f"Hai raccolto {self.name}, ora è nel tuo inventario."}]

    def drop(self, new_position: str):
        if self.position != EntityEnum.inventario:
            return [{"text": f"Non hai {self.name} nell'inventario!"}]

        self.position = new_position
        return [{"text": f"Hai lasciato {self.name} nella {new_position}."}]

    def interact(self, gs: GameState, entity: str|None) -> str|None: return None

# Stanza 0
@dataclass
class Chiave(Entity):
    name: ClassVar[str] = EntityEnum.chiave
    pickable: bool = True
    position: str = RoomEnum.stanza_vuota

    def describe(self, gs: GameState) -> str:
        if self.position == EntityEnum.inventario:
            return [{"text": "Una chiave luccicante."}]
        else:
            return [{"text": "Una chiave luccicante si trova a terra al centro della stanza."}]


@dataclass
class Cassa(Entity):
    name: ClassVar[str] = EntityEnum.cassa
    position: str = RoomEnum.stanza_vuota
    open: bool = False

    def describe(self, gs: GameState) -> str:
        if self.open:
            return [{"text": "Una cassa aperta."}]
        else:
            return [{"text": "È chiusa da un robusto lucchetto. Ti serve qualcosa per aprirla."}]

        
    def apri_cassa(self, gs: GameState):
        if self.open:
            return [{"text": f"La {self.name} è stata già aperta!"}]
        
        return [{"text": "È chiusa da un robusto lucchetto. Ti serve qualcosa per aprirla."}]

    def apri_cassa_chiave(self, gs: GameState):
        if self.open:
            return [{"text": f"La {self.name} è stata già aperta!"}]
        
        if gs.entities[EntityEnum.chiave].position != EntityEnum.inventario:
            return [{"text": f"Quale {EntityEnum.chiave}?"}]

        self.open = True
        gs.entities[EntityEnum.biglietto] = Biglietto()
        gs.entities[EntityEnum.mattone] = Mattone()
        del gs.entities[EntityEnum.chiave]

        return [{"text": "La chiave entra perfettamente nella serratura del lucchetto. La giri e la cassa si apre: all'interno trovi un biglietto e un mattone!"}]

    def interact(self, gs: GameState, entity: str|None) -> str:
        if not entity:
            return self.apri_cassa(gs)

        if entity == EntityEnum.chiave:
            return self.apri_cassa_chiave(gs)

        return None


@dataclass
class Mattone(Entity):
    name: ClassVar[str] = EntityEnum.mattone
    pickable: bool = True
    position: str = RoomEnum.stanza_vuota

    def describe(self, gs: GameState) -> str:
        return [{"text": "Un mattone."}]


@dataclass
class Biglietto(Entity):
    name: ClassVar[str] = EntityEnum.biglietto
    pickable: bool = True
    position: str = RoomEnum.stanza_vuota

    def describe(self, gs: GameState) -> str:
        return [{"photo": "https://github.com/lauraqua/PiramiRASA/blob/main/media/image/bigliettino.jpeg?raw=true"}]


    def interact(self, gs: GameState, entity: str|None) -> str:
        if self.position != EntityEnum.inventario:
            return [{"text": f"Quale {self.name}?"}]

        return self.describe(gs)
    

@dataclass
class Porta(Entity):
    name: ClassVar[str] = EntityEnum.porta
    position: str = RoomEnum.stanza_vuota
    open: bool = False

    def describe(self, gs: GameState) -> str:
        if self.open:
            return [{"text": "Porta aperta."}]
        else:
            return [{"text": "Una porta decisamente datata e malridotta, ma non abbastanza per abbatterla a mano."}]


    def apri_porta(self, gs: GameState):
        if self.open:
            return [{"text": f"La {self.name} è stata già aperta!"}]
        
        return [{"text": "Provi a spingerla, ma non si muove di un millimetro."}]


    def apri_porta_chiave(self, gs: GameState):
        if self.open:
            return [{"text": f"La {self.name} è stata già aperta!"}]
        
        if gs.entities[EntityEnum.chiave].position != EntityEnum.inventario:
            return [{"text": f"Quale {EntityEnum.chiave}?"}]
        
        return [{"text": "La chiave è troppo piccola per l'ingombrante serratura della porta."}]


    def apri_porta_mattone(self, gs: GameState):
        if self.open:
            return [{"text": f"La {self.name} è stata già aperta!"}]
        
        if gs.entities[EntityEnum.mattone].position != EntityEnum.inventario:
            return [{"text": f"Quale {EntityEnum.mattone}?"}]
        
        self.open = True
        del gs.entities[EntityEnum.mattone]
        gs.rooms[RoomEnum.stanza_vuota].directions["nord"][1] = True
        
        return [{"text": "Carichi con tutta la forza che hai e lanci il mattone contro la porta. Il legno cede e la porta si apre!"}]

    
    def interact(self, gs: GameState, entity: str|None) -> str:
        if not entity:
            return self.apri_porta(gs)

        if entity == EntityEnum.chiave:
            return self.apri_porta_chiave(gs)
        elif entity == EntityEnum.mattone:
            return self.apri_porta_mattone(gs)

        return None

# Stanza 1
@dataclass
class LevaRossa(Entity):
    name: ClassVar[str] = EntityEnum.leva_rossa
    position: str = RoomEnum.stanza_leve

    def describe(self, gs: GameState) -> str:
        return [{"text": f"Una {self.name}"}]

    def interact(self, gs: GameState, entity: str|None) -> str:
        # GameOver!
        gs.reset()

        return [{"text": "La leva ha fatto crollare l'intera piramide con te dentro. Game over!"}]


@dataclass
class LevaGialla(Entity):
    name: ClassVar[str] = EntityEnum.leva_gialla
    position: str = RoomEnum.stanza_leve

    def describe(self, gs: GameState) -> str:
        return [{"text": f"Una {self.name}"}]

    def interact(self, gs: GameState, entity: str|None) -> str:
        gs.entities[EntityEnum.spada] = Spada()

        return [{"text": "Si apre un misterioso varco dal soffitto e un pesante oggetto cade a terra, per fortuna non eri lì sotto altrimenti non potresti raccontarlo. A terra una spada di legno ti attende."}, {"photo": "https://raw.githubusercontent.com/lauraqua/PiramiRASA/main/media/image/wood_sword.png"}]

    
@dataclass
class LevaBlu(Entity):
    name: ClassVar[str] = EntityEnum.leva_blu
    position: str = RoomEnum.stanza_leve

    def describe(self, gs: GameState) -> str:
        return [{"text": f"Una {self.name}"}]

    def interact(self, gs: GameState, entity: str|None) -> str:
        gs.rooms[RoomEnum.stanza_leve].directions["nord"][1] = True
        gs.rooms[RoomEnum.stanza_leve].directions["est"][1] = True
        gs.rooms[RoomEnum.stanza_leve].directions["ovest"][1] = True

        return [{"text": "La leva ha aperto una grande porta di fronte a te e le 2 laterali"}]

    
@dataclass
class Spada(Entity):
    name: ClassVar[str] = EntityEnum.spada
    pickable: bool = True
    position: str = RoomEnum.stanza_leve
    breaking: int = 10
    
    def describe(self, gs: GameState) -> str:
        return [{"text": f'Una spada di legno. Sul manico c\'è inciso il nome "Marco B."'}]
    
    def interact(self, gs: GameState, entity: str|None) -> str:
        if not entity:
            return [{"text": f"Tiri un colpo all'aria con la tua fantastica spada"}]
        elif self.breaking == 0:
            del gs.entities[self.name]
            return [{"text": f"Evidentemente hai usato male la tua spada perché con questo colpo si spezza di netto"}]
        else:
            self.breaking -= 1
            return [{"text": f"Provi a colpire {entity}, ma la spada è poco affilata quindi non arrechi danno"}]

# Stanza 2
@dataclass
class Mercante(Entity):
    name: ClassVar[str] = EntityEnum.mercante
    pickable: bool = False
    position: str = RoomEnum.stanza_del_mercante

    def describe(self, gs: GameState) -> str:
        if not self.interacted:
            self.interacted = True
            return [{"text": "Oh qual buon vento, non se ne vedono di vivi come te ai giorni d'oggi, devi darmi una mano, come vedi ho perso uno dei miei occhi, vorrei che tu mi aiutassi a cercarlo, io sono sempre bloccato qui, ma tu sembra voglia girare tutta la piramide. Se me lo porterai ti ricompenserò!"}]
        elif EntityEnum.rubino in EntityEnum.inventario:
            [{"text": "Mio dio! Non credo al mio occhio! Il mio rubino! Ti ringrazio infinitamente. Ecco, per ringraziarti, 5 monete, te le sei proprio meritate!"}]
        else:
            [{"text": "Ehi sei venuto per comprare qualcosa? Ecco ecco, qui al tavolo c'è tutto ciò di cui potresti aver bisogno"}]

@dataclass
class Scala(Entity):
    name: ClassVar[str] = EntityEnum.scala
    pickable: bool = False
    position: str = RoomEnum.stanza_del_mercante

    def describe(self, gs: GameState) -> str: 
        return [{"text": "Una scala di pochi gradini, utile per raggiungere scaffali alti"}]

# Stanza 5
@dataclass
class Pulsante(Entity):
    name: ClassVar[str] = EntityEnum.pulsante
    position: str = RoomEnum.stanza_rotonda

    def describe(self, gs: GameState) -> str:
        return [{"text": 'Un pulsante rosso.'}]

    def interact(self, gs: GameState, entity: str|None) -> str:
        gs.rooms[RoomEnum.stanza_rotonda].directions["nord"][1] = gs.rooms[RoomEnum.stanza_rotonda].directions["est"][1]
        gs.rooms[RoomEnum.stanza_rotonda].directions["sud"][1] = gs.rooms[RoomEnum.stanza_rotonda].directions["est"][1]
        gs.rooms[RoomEnum.stanza_rotonda].directions["est"][1] = not gs.rooms[RoomEnum.stanza_rotonda].directions["nord"][1]
        gs.rooms[RoomEnum.stanza_rotonda].directions["ovest"][1] = not gs.rooms[RoomEnum.stanza_rotonda].directions["nord"][1]

        return [{"text": "La stanza improvvisamente inizia a muoversi producendo un rumore fortissimo, o forse sei tu a muoverti e a girare su te stesso, che cosa hai bevuto? Dopo pochi secondi tutto si ferma, sei estremamente disorientato."}]
