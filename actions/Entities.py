from __future__ import annotations
from dataclasses import dataclass
from typing import ClassVar, TYPE_CHECKING
from .strings import EntityEnum, RoomEnum, EnumMsg
import random
if TYPE_CHECKING:
    from .GameState import GameState

ENTITY_REGISTRY: dict[str, type[Entity]] = {}

@dataclass
class Entity:
    name: ClassVar[str] = ""
    pickable: bool = False
    position: str = ""
    interacted: bool = False
    price: int = 0
    weight: int = 0

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if cls.name:
            ENTITY_REGISTRY[cls.name] = cls

    def describe(self, gs: GameState) -> list[dict[str, str]]: return [{"": ""}]

    def add_to_inventory(self, gs: GameState):
        if self.position == EntityEnum.inventario:
            return [{"text": f"Hai già {self.name} nell'inventario."}]
        
        if self.position != gs.player_position:
            return [{"text": f" Non vedo {self.name}."}]
        
        if not self.pickable:
            return [{"text": f"Non puoi prendere {self.name}"}]

        if self.price > 0 and self.position == RoomEnum.stanza_del_mercante:
            if gs.coins < self.price:
                return [{"text": f"Non hai abbastanza monete per comprare {self.name} (costa {self.price}, ne hai {gs.coins})."}]

            if gs.get_remaining_inventory_weight() - self.weight < 0:
                response = f"Hai comprato {self.name} per {self.price} monete, ma non hai spazio nel tuo inventario, quindi per ora rimane qui."
            else:
                self.position = EntityEnum.inventario
                response = f"Hai comprato {self.name} per {self.price} monete, ora è nel tuo inventario."

            gs.coins -= self.price
            self.pickable = True
            self.price = 0

            if gs.coins == 0:
                response += " Non hai più monete."
            elif gs.coins == 1:
                response += " Hai ancora 1 moneta."
            else:
                response += f" Hai ancora {gs.coins} monete."
        else: 
            if gs.get_remaining_inventory_weight() - self.weight < 0:
                response = f"Non hai spazio nel tuo inventario, vieni a riprendertelo quando lo avrai liberato."
            else:
                self.position = EntityEnum.inventario
                response = f"Hai raccolto {self.name}, ora è nel tuo inventario."
        
        return [{"text": response}]
        

    def drop(self, new_position: str):
        if self.position != EntityEnum.inventario:
            return [{"text": f"Non hai {self.name} nell'inventario!"}]

        self.position = new_position
        return [{"text": f"Hai lasciato {self.name} nella {new_position}."}]

    def interact(self, gs: GameState, entity: str|None) -> str|None: 
        if not entity:
            return self.describe(gs)
        
        return [{"text": EnumMsg.interazione_mancante.format(self.name, entity)}]

# Stanza 0
@dataclass
class Chiave(Entity):
    name: ClassVar[str] = EntityEnum.chiave
    pickable: bool = True
    position: str = RoomEnum.stanza_vuota
    weight: int = 1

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
    weight: int = 3

    def describe(self, gs: GameState) -> str:
        return [{"text": "Un mattone."}]


@dataclass
class Biglietto(Entity):
    name: ClassVar[str] = EntityEnum.biglietto
    pickable: bool = True
    position: str = RoomEnum.stanza_vuota
    weight: int = 1

    def describe(self, gs: GameState) -> str:
        return [{"text": "Un biglietto."}]

    def interact(self, gs: GameState, entity: str|None) -> str:
        if self.position != EntityEnum.inventario:
            return [{"text": f"Quale {self.name}?"}]

        del gs.entities[EntityEnum.biglietto]
        return [{"photo": "https://github.com/lauraqua/PiramiRASA/blob/main/media/image/bigliettino.jpeg?raw=true"}]
    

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
    weight: int = 2
    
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
            return [{"text": "Una mummia con un solo occhio, un rubino, che è intenta a venderti anche le tue stesse cose se potesse"}]

    def interact(self, gs: GameState, entity: str|None) -> str:
        if not self.interacted:
            self.interacted = True
            return [{"text": "Oh qual buon vento, non se ne vedono di vivi come te ai giorni d'oggi, devi darmi una mano, come vedi ho perso uno dei miei occhi, vorrei che tu mi aiutassi a cercarlo, io sono sempre bloccato qui, ma tu sembra voglia girare tutta la piramide. Se me lo porterai ti ricompenserò!"}]
        elif EntityEnum.rubino in gs.inventory:
            gs.coins += 5
            del gs.entities[EntityEnum.rubino]
            return  [{"text": "Mio dio! Non credo al mio occhio! Il mio rubino! Ti ringrazio infinitamente. Ecco, per ringraziarti, 5 monete, te le sei proprio meritate!"}]
        elif not gs.coins:
            return [{"text": "Straniero, vedo che non hai monete con te, sei per caso venuto per rubare qualcosa? Se è così te la dovrai vedere con me!"}]
        else:
            if gs.coins == 0:
                msg = f"Ehi vedo che non hai monete"
            elif gs.coins == 1:
                msg = f"Ehi vedo che hai 1 moneta"
            else:
                msg = f"Ehi vedo che hai *ben* {gs.coins} monete"
            msg += ", sei venuto per comprare qualcosa? Ecco ecco, qui al tavolo c'è tutto ciò di cui potresti aver bisogno"
            shop_items = [
                (EntityEnum.scala, f"Scala ({gs.entities[EntityEnum.scala].price} monete)"),
                (EntityEnum.papiro_1, f"Papiro 1 ({gs.entities[EntityEnum.scala].price} monete)"),
                (EntityEnum.papiro_2, f"Papiro 2 ({gs.entities[EntityEnum.scala].price} monete)"),
                (EntityEnum.stivaletti, f"Stivaletti ({gs.entities[EntityEnum.scala].price} monete)"),
                (EntityEnum.chiave_bagno, f"Chiave bagno ({gs.entities[EntityEnum.scala].price} monete)"),
            ]

            items = []
            for item_enum, label in shop_items:
                if item_enum in gs.entities and gs.entities[item_enum].position == RoomEnum.stanza_del_mercante:
                    items += [{"text": label}]

            if not items:
                return [{"text": msg, "parse_mode": "Markdown"}] + [{"text": "Hai già comprato tutto quello che avevo sul tavolo!"}]

            return [{"text": msg, "parse_mode": "Markdown"}] + items

        
@dataclass
class Scala(Entity):
    name: ClassVar[str] = EntityEnum.scala
    pickable: bool = True # bisogna prima comprarla
    position: str = RoomEnum.stanza_del_mercante
    price: int = 3
    weight: int = 3

    def describe(self, gs: GameState) -> str: 
        return [{"text": "Una scala di pochi gradini, utile per raggiungere scaffali alti"}]


@dataclass
class Papiro1(Entity):
    name: ClassVar[str] = EntityEnum.papiro_1
    pickable: bool = True # bisogna prima comprarlo
    position: str = RoomEnum.stanza_del_mercante
    price: int = 1
    weight: int = 1

    def describe(self, gs: GameState) -> str: 
        return [{"text": "Un papiro arrotolato"}]
    
    def interact(self, gs: GameState, entity: str|None) -> str:
        if self.position != EntityEnum.inventario:
            return [{"text": f"Quale {self.name}?"}]

        del gs.entities[EntityEnum.papiro_1]
        return [{"text": "Spesso ripeto sottovoce\n che si deve vivere di ricordi solo\n quando mi sono rimasti pochi giorni.\nQuello che è passato\nè come se non ci fosse mai stato.\nIl passato è un laccio che\nstringe la gola alla mia mente\ne toglie energie per affrontare il mio presente.\nIl passato è solo fumo\ndi chi non ha vissuto.\nQuello che ho già visto\nnon conta più niente.\nIl passato ed il futuro\nnon sono realtà ma solo effimere illusioni.\nDevo liberarmi del tempo\ne vivere il presente giacché non esiste altro tempo\nche questo meraviglioso istante"}]


@dataclass
class Papiro2(Entity):
    name: ClassVar[str] = EntityEnum.papiro_2
    pickable: bool = True  # bisogna prima comprarlo
    position: str = RoomEnum.stanza_del_mercante
    price: int = 1
    weight: int = 1

    def describe(self, gs: GameState) -> str: 
        return [{"text": "Un papiro arrotolato"}]
    
    def interact(self, gs: GameState, entity: str|None) -> str:
        if self.position != EntityEnum.inventario:
            return [{"text": f"Quale {self.name}?"}]

        del gs.entities[EntityEnum.papiro_2]
        return [{"text": "Tre: Numero formato da tre unità, il terzo della serie naturale dei numeri, successivo al due (in cifre arabe 3, nella numerazione romana III). Il tre è uno dei più importanti e diffusi numeri sacri, che nelle religioni politeistiche spesso porta alla formazione di triadi divine. Sull'origine di tale carattere sono state formulate varie ipotesi, ma nessuna appare di validità universale."}]


@dataclass
class Stivaletti(Entity):
    name: ClassVar[str] = EntityEnum.stivaletti
    pickable: bool = True  # bisogna prima comprarlo
    position: str = RoomEnum.stanza_del_mercante
    price: int = 3

    def describe(self, gs: GameState) -> str: 
        return [{"text": "Stivaletti con paillette"}]
    
    def interact(self, gs: GameState, entity: str|None) -> str:
        # L'idea è che se abbiamo le vite, quando cadi da bagno e stanza dei gatti ti toglie una vita
        return [{"text": "Hai indossato gli stivaletti"}]


@dataclass
class ChiaveBagno(Entity):
    name: ClassVar[str] = EntityEnum.chiave_bagno
    pickable: bool = True  # bisogna prima comprarla
    position: str = RoomEnum.stanza_del_mercante
    price: int = 1
    weight: int = 1

    def describe(self, gs: GameState) -> str: 
        return [{"text": "La chiave del bagno"}]
    
    def interact(self, gs: GameState, entity: str|None) -> str:
          return [{"text": ""}]
         
         
# Stanza 3
@dataclass
class Vaso1(Entity):
    name: ClassVar[str] = EntityEnum.vaso_1
    pickable: bool = False
    position: str = RoomEnum.biblioteca
    interacted: bool = False

    def describe(self, gs: GameState) -> str: 
        if not self.interacted:
            return [{"text": "Un vaso pieno di un liquido torbido e maleodorante"}]
        else:
            return [{"text": "Un vaso vuoto"}]
    
    def interact(self, gs: GameState, entity: str|None) -> str:
        # da aggiungere la perdita di vita
        if not self.interacted:
            self.interacted = True
            return [{"text": "Pessima idea bere un liquido che probabilmente è lì da anni, appena lo ingoi senti un dolore atroce allo stomaco. Perdi 2 vite."}]
        else:
            return [{"text": "Il vaso vuoto è ancorato a terra, che vuoi farci?"}]

 
@dataclass
class Vaso2(Entity):
    name: ClassVar[str] = EntityEnum.vaso_2
    pickable: bool = False
    position: str = RoomEnum.biblioteca
    interacted: bool = False

    def describe(self, gs: GameState) -> str: 
        if not self.interacted:
            return [{"text": "Un vaso pieno di un liquido torbido e maleodorante"}]
        else:
            return [{"text": "Un vaso vuoto"}]
        
    def interact(self, gs: GameState, entity: str|None) -> str:
        # da aggiungere stato di ubriachezza
        if not self.interacted:
            self.interacted = True
            gs.coins += 1
            return [{"text": "Che strano questa roba ha proprio il sapore di tequila, bevi l'intero vaso in un sorso solo e che sorpresa sei ubriaco!"}, {"text": "Sul fondo c'era una moneta, la metti in saccoccia."}]
        else:
            return [{"text": "Il vaso vuoto è ancorato a terra, che vuoi farci?"}]


@dataclass
class Vaso3(Entity):
    name: ClassVar[str] = EntityEnum.vaso_3
    pickable: bool = False
    position: str = RoomEnum.biblioteca
    interacted: bool = False

    def describe(self, gs: GameState) -> str: 
        if not self.interacted:
            return [{"text": "Un vaso pieno di un liquido torbido e maleodorante"}]
        else:
            return [{"text": "Un vaso vuoto"}]
        
   
    def interact(self, gs: GameState, entity: str|None) -> str:
        # da aggiungere slot inventario
        if not self.interacted:
            self.interacted = True
            gs.max_inventory_weight += 1
            return [{"text": "Che schifo il sapore di spinaci! Però ora ti senti un po' più forte. E' stato aggiunto +1 kg di spazio nell'inventario."}]
        else:
            return [{"text": "Il vaso vuoto è ancorato a terra, che vuoi farci?"}]
        
         
@dataclass
class Vaso4(Entity):
    name: ClassVar[str] = EntityEnum.vaso_4
    pickable: bool = False
    position: str = RoomEnum.biblioteca
    interacted: bool = False

    def describe(self, gs: GameState) -> str: 
        if not self.interacted:
            return [{"text": "Un vaso pieno di un liquido torbido e maleodorante"}]
        else:
            return [{"text": "Un vaso vuoto"}]
    
    def interact(self, gs: GameState, entity: str|None) -> str:
        if not self.interacted:
            self.interacted = True
            gs.reset()
            return [{"text": "Dopo aver bevuto la cosa con il sapore più terribile che tu abbia mai provato, perdi i tuoi sensi e cadi a peso morto. Game Over!"}]
        else:
            return [{"text": "Il vaso vuoto è ancorato a terra, che vuoi farci?"}]
        

@dataclass
class Vaso5(Entity):
    name: ClassVar[str] = EntityEnum.vaso_5
    pickable: bool = False
    position: str = RoomEnum.biblioteca
    interacted: bool = False

    def describe(self, gs: GameState) -> str: 
        if not self.interacted:
            return [{"text": "Un vaso pieno di un liquido torbido e maleodorante"}]
        else:
            return [{"text": "Un vaso vuoto"}]
    
    def interact(self, gs: GameState, entity: str|None) -> str:
        if not self.interacted:
            self.interacted = True
            return [{"text": "Ti è andata bene (o male), questa è solo acqua."}]
        else:
            return [{"text": "Il vaso vuoto è ancorato a terra, che vuoi farci?"}]


@dataclass
class PezzoAffresco(Entity):
    name: ClassVar[str] = EntityEnum.pezzo_affresco
    pickable: bool = True
    position: str = RoomEnum.biblioteca
    weight: int = 1
    picked: bool = False

    def describe(self, gs: GameState) -> str: 
        return [{"text": "Sembra parte di un quadro, come se fosse stato tolto dal suo posto originale."}]
    
    def interact(self, gs: GameState, entity: str|None) -> str:
        if self.position != EntityEnum.inventario:
            return [{"text": f"Quale {self.name}?"}]

        if gs.player_position != RoomEnum.stanza_dei_gatti:
            return self.describe(gs)
        
        gs.rooms[RoomEnum.stanza_dei_gatti].directions["nord"][1] = True
        return  [{"text": "Il pezzo entra precisamente nel buco presente nel muro, si è aperta una porta nel muro a nord."}]

    def add_to_inventory(self, gs: GameState):
        if self.position == EntityEnum.inventario:
            return [{"text": f"Hai già {self.name} nell'inventario."}]
        
        if gs.player_position != self.position:
            return [{"text": f" Non vedo {self.name}."}]

        # Bisogna controllare se c'è la scala solo la prima volta che viene preso, altrimenti
        # viene lasciato per terra e si può prendere senza scala 
        if not self.picked and (EntityEnum.scala not in gs.entities or gs.entities[EntityEnum.scala].position != RoomEnum.biblioteca):
            return [{"text": f"Non arrivi al {self.name}, è troppo in alto."}]

        if gs.get_remaining_inventory_weight() - self.weight < 0:
            return [{"text": f"Non hai spazio nel tuo inventario, vieni a riprendertelo quando lo avrai liberato."}]

        self.position = EntityEnum.inventario
        if not self.picked: 
            self.picked = True
            return [{"text": f"Sali sulla scala e raccogli {self.name}, ora è nel tuo inventario."}]
        
        return [{"text": f"Hai raccolto {self.name}, ora è nel tuo inventario."}]
    
# Stanza 4
@dataclass
class CapitanUncino(Entity):
    name: ClassVar[str] = EntityEnum.capitan_uncino
    pickable: bool = False
    position: str = RoomEnum.stanza_dei_giochi

    def describe(self, gs: GameState) -> str: 
            return [{"text": "Una mummia pirata? In una piramide? Eviterò di farmi domande..."}]
                
    def interact(self, gs: GameState, entity: str|None) -> str:
        return [{"text": "Capitan Uncino: \"Giovane su, vieni a sederti con noi e a giocare un po'.\""}]
    
@dataclass
class GambaDiLegno(Entity):
    name: ClassVar[str] = EntityEnum.gamba_di_legno
    pickable: bool = False
    position: str = RoomEnum.stanza_dei_giochi

    def describe(self, gs: GameState) -> str: 
        return [{"text": "Un'irritante mummia saccente che ti fissa in malo modo, ha una gamba di legno che continua a sbattere rumorosamente a terra."}]
    
    def interact(self, gs: GameState, entity: str|None) -> str:
        return [{"text": "Gamba di legno: \"Smettila di fissare la mia gamba mancante e siediti su quella maledetta sedia.\""}]
    
@dataclass
class Sgambato(Entity):
    name: ClassVar[str] = EntityEnum.sgambato
    pickable: bool = False
    position: str = RoomEnum.stanza_dei_giochi
    
    def describe(self, gs: GameState) -> str: 
            return [{"text": "La mummia più accogliente tra le 3, anche la più timida e impacciata, sia forse che non vede un attraente ladro da un po'?👀"}]

    def interact(self, gs: GameState, entity: str|None) -> str:
        return [{"text": "Sgambato:\"he-hey ciao, ci mancherebbe il quarto, se hai voglia di sederti e giocare un po' sei il benvenuto.\""}]

@dataclass
class Dadi(Entity):
    name: ClassVar[str] = EntityEnum.dadi
    pickable: bool = False
    position: str = RoomEnum.stanza_dei_giochi
    interacted: bool = False

    def describe(self, gs: GameState) -> str: 
        return [{"text": "Dadi, uno dei più antichi giochi del mondo. Le regole sono semplici: a turno ogni giocatore tira 2 dadi, se la loro somma è 7 ha vinto."}]
    
    def interact(self, gs: GameState, entity: str | None) -> list[dict]:
        if (gs.coins < 1): return[{"text": "Non hai abbastanza *Monete* per giocare", "parse_mode": "Markdown"}]
        gs.coins -= 1
        winnerName: str = ""

        return_lst = [{"text": "Vince chi fa per primo 7."}]

        while True:
            opponentDice1: int = random.randrange(1, 7)
            opponentDice2: int = random.randrange(1, 7)
                
            playerDice1: int = random.randrange(1, 7)
            playerDice2: int = random.randrange(1, 7)
            return_lst += [{"text":f"Hai tirato {playerDice1} e {playerDice2}"}, {"text": f"Capitan Uncino ha tirato {opponentDice1} e {opponentDice2}"}]

            #pareggio
            if playerDice1 + playerDice2 == 7 and opponentDice1 + opponentDice2 == 7:
                return_lst += [{"text": "Sgambato: Pareggio! Nessuno vince."}]
                continue

            #vince il player
            if (playerDice1 + playerDice2 == 7):
                gs.coins += 2
                winnerName = "lo Straniero"
                break

            #vince l'avversario
            if (opponentDice1 + opponentDice2 == 7):
                winnerName = "Capitan Uncino"
                break
            
            return_lst += [{"text": "Nessuno ha fatto 7! Ritirate."}]
            continue
            
        return return_lst + [{"text": f"Sgambato: Il vincitore è {winnerName}"}]

    
# Stanza 5
@dataclass
class Pulsante(Entity):
    name: ClassVar[str] = EntityEnum.pulsante
    position: str = RoomEnum.stanza_rotonda

    def describe(self, gs: GameState) -> str:
        return [{"text": 'Un pulsante rosso.'}]

    def interact(self, gs: GameState, entity: str|None) -> str:
        if gs.rooms[RoomEnum.stanza_rotonda].directions["nord"] == "":
            gs.rooms[RoomEnum.stanza_rotonda].directions = {
                "nord": (RoomEnum.stanza_del_sarcofago, True),
                "est": ("", False),
                "sud": (RoomEnum.stanza_leve, True),
                "ovest": ("", False)
            }
        else:
            gs.rooms[RoomEnum.stanza_rotonda].directions = {
                "nord": ("", False),
                "est": (RoomEnum.sala_da_bagno, True),
                "sud": ("", False),
                "ovest": (RoomEnum.stanza_dei_gatti, True)
            }

        return [{"text": "La stanza improvvisamente inizia a muoversi producendo un rumore fortissimo, o forse sei tu a muoverti e a girare su te stesso, che cosa hai bevuto? Dopo pochi secondi tutto si ferma, sei estremamente disorientato."}]

# Stanza 6
@dataclass
class Rubino(Entity):
    name: ClassVar[str] = EntityEnum.rubino
    pickable: bool = True
    position: str = RoomEnum.sala_da_bagno
    weight: int = 1

    def describe(self, gs: GameState) -> str: 
        return [{"text": "Un rubino incastonato a terra, come ci sarà finito lì?"}]
    
    def interact(self, gs: GameState, entity: str|None) -> str:
        gs.player_position = RoomEnum.stanza_dei_giochi
        return [{"text": "Il pavimento crolla causando rumore fortissimo, una volta ripreso dalla caduta ti guardi intorno e... sei nella stanza dei giochi con le mummie che ti fissano."}]
    
@dataclass
class PortaBagno(Entity):
    name: ClassVar[str] = EntityEnum.porta_bagno
    pickable: bool = False
    position: str = RoomEnum.sala_da_bagno
    open: bool = False

    def describe(self, gs: GameState) -> str: 
        return [{"text": "Una lurida porta chiusa, sicuro di volerla aprire?"}]
    
    def apri_porta_chiave(self, gs: GameState):
        if self.open:
            return [{"text": f"La {self.name} è stata già aperta!"}]
        
        if gs.entities[EntityEnum.chiave].position != EntityEnum.inventario:
            return [{"text": f"Quale {EntityEnum.chiave}?"}]

        self.open = True
        gs.entities[EntityEnum.rubino] = Rubino()
        del gs.entities[EntityEnum.chiave]

        return [{"text": "Temerario devo dire. Apri la porta del bagno con la relativa chiave,  spalanchi la porta e ti arriva una vampata di un odore terribile, sopravvissuto a questo probabilmente sarai immortale. Apri la porta e vedi lerciume ovunque, ma sul pavimento qualcosa sembra brillare… ma che ci fa un rubino qui dentro?"}]
        
        
# Stanza 7
@dataclass
class Gatto(Entity):
    name: ClassVar[str] = EntityEnum.gatto
    pickable: bool = False
    position: str = RoomEnum.stanza_dei_gatti

    def describe(self, gs: GameState) -> str: 
        return [{"text": "Ti avvicini a uno tra le decine di gatti presenti nella stanza, lo guardi negli occhi e lui guarda te. E' un normale gatto."}]
    
    def interact(self, gs: GameState, entity: str|None) -> str:
        response = [{"text": "Accarezzi il gatto e ti fa le fusa."}]

        if not self.interacted:
            self.interacted = True
            gs.coins += 1
            if random.randrange(2):
                response.append({"text": "Il gatto vomita una moneta, la raccogli."})
            else:
                response.append({"text": "Dal pelo cade una moneta, la raccogli."})

        return response


@dataclass
class Enigma(Entity):
    name: ClassVar[str] = EntityEnum.enigma
    pickable: bool = False
    position: str = RoomEnum.stanza_dei_gatti

    def describe(self, gs: GameState) -> str: 
        return [{"text": "Sul muro è presente un enigma: 'A + C = D, A x B = C, C - B = B, A x 4 = D ; La prima lettera è il primo numero. Cavolo parlano ostrogoto!"}]


# Stanza 8
@dataclass
class Pazzo(Entity):
    name: ClassVar[str] = EntityEnum.pazzo
    pickable: bool = False
    position: str = RoomEnum.stanza_di_reclusione

    def describe(self, gs: GameState) -> str: 
        return [{"text": "Ti avvicini e vedi che c'è una mummia accovacciata che guarda tutto intorno alla stanza; seguendo il suo sguardo noti che in tutti i muri e nel soffitto ci sono scritti dei “7”."}]
    
    def interact(self, gs: GameState, entity: str|None) -> str:
        return [{"text": "Pazzo: \"sette. sette. sette. Il numero massimo di ogni cosa. sette. sette. \""}]
    
    
@dataclass
class ScrittaMuro(Entity):
    name: ClassVar[str] = EntityEnum.scritta_muro
    pickable: bool = False
    position: str = RoomEnum.stanza_di_reclusione

    def describe(self, gs: GameState) -> str: 
        return [{"text": "Sul muro sono presenti 7 di ogni dimensione e di colore rosso intenso, chissà con quale strano inchiostro ha scirtto il pazzo🤔."}]


# Stanza 9
@dataclass
class Sarcofago(Entity):
    name: ClassVar[str] = EntityEnum.sarcofago
    pickable: bool = False
    position: str = RoomEnum.stanza_del_sarcofago

    def describe(self, gs: GameState) -> str: 
        return [{"text": "Vedi un grande sarcofago al centro della stanza, con il coperchio appoggiato al lato."}]


@dataclass
class PortaDorata(Entity):
    name: ClassVar[str] = EntityEnum.porta_dorata
    pickable: bool = False
    position: str = RoomEnum.stanza_del_sarcofago

    def describe(self, gs: GameState) -> str: 
        return [{"text": "Enorme portone dorato, con ogni tipo di pietra preziosa incastonata e un meccanismo che lo tiene chiuso. Ispezionandolo meglio, vedi che c'è un buco per inserire una combinazione di 4 numeri, quale sarà mai..."}] 