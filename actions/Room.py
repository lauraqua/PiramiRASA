from __future__ import annotations
from dataclasses import dataclass
from dataclasses import dataclass, field
from typing import ClassVar, TYPE_CHECKING, Dict
from .strings import EntityEnum, RoomEnum
from .Entities import *

if TYPE_CHECKING:
    from .GameState import GameState


@dataclass
class Room:
    name: ClassVar[str] = ""
    visited: bool = False
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": ["", False],
        "est": ["", False],
        "sud": ["", False],
        "ovest": ["", False]
    })

    def floor_items(self, gs: GameState) -> str:
        description = "Oggetti presenti: "

        for entity in gs.entities.values():
            if entity.position == self.name:
                price = gs.entities[entity.name].price
                if price == 1:
                    description += f"{entity.name} ({price} moneta), "
                elif price > 1:
                    description += f"{entity.name} ({price} monete), "
                else:
                    description += f"{entity.name}, "

        if description[-2:] == ", ":
            description = description[:-2] + "."

        # check if items have been added
        if description[-1] != ".":
            description = ""

        return {"text": description}

    def directions_description(self, gs: GameState) -> str:
        description = ""

        for direction, (room, visible) in gs.rooms[gs.player_position].directions.items():
            if room:
                if gs.rooms[room].visited and visible:
                    description += "A " + direction + " vedi la *" + room + "*.\n"
                else: 
                    description += "A " + direction + " vedi una porta.\n"

        return {"text": description, "parse_mode": "Markdown"}
    
    def describe(self, gs: GameState) -> str:
        return [self.floor_items(gs), self.directions_description(gs)]


@dataclass
class StanzaVuota(Room):
    name: ClassVar[str] = RoomEnum.stanza_vuota
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": [RoomEnum.stanza_leve, False],
        "est": ["", False],
        "sud": ["", False],
        "ovest": ["", False]
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True

            gs.entities[EntityEnum.chiave] = Chiave()
            gs.entities[EntityEnum.cassa] = Cassa()
            gs.entities[EntityEnum.porta] = Porta()

            return [{"text": "Ti trovi in una stanza buia e polverosa, nell'oscurità noti un oggetto luccicante e uno ingombrante, sono una chiave e una cassa."}] + super().describe(gs)
            
        stato_cassa = "aperta" if gs.entities[EntityEnum.cassa].open else "chiusa"
        return [{"text": f"Ti trovi in una stanza buia e polverosa ed è presente una cassa {stato_cassa}."}] + super().describe(gs)


@dataclass
class StanzaLeve(Room):
    name: ClassVar[str] = RoomEnum.stanza_leve
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": [RoomEnum.stanza_rotonda, False],
        "est": [RoomEnum.biblioteca, False],
        "sud": [RoomEnum.stanza_vuota, True],
        "ovest": [RoomEnum.stanza_del_mercante, False]
    })

    def describe(self, gs: GameState) -> str:
        gs.rooms[RoomEnum.stanza_rotonda].directions = {
            "nord": [RoomEnum.stanza_del_sarcofago, True],
            "est": ["", False],
            "sud": [RoomEnum.stanza_leve, True],
            "ovest": ["", False]
        }

        if not self.visited:
            self.visited = True

            gs.entities[EntityEnum.leva_rossa] = LevaRossa()
            gs.entities[EntityEnum.leva_gialla] = LevaGialla()
            gs.entities[EntityEnum.leva_blu] = LevaBlu()

            return [{"text": "Ti trovi nella polverosa stanza delle leve, completamente vuota se non fosse per le 3 Leve che vedi di fronte a te, una a sinistra Rossa, una centrale Blu e una a destra Gialla."}] + super().describe(gs)
        
        return [{"text": "Una stanza vuota con 3 leve: una Leva Rossa, una Leva Blu e una Leva Gialla"}] + super().describe(gs)


@dataclass
class StanzaDelMercante(Room):
    name: ClassVar[str] = RoomEnum.stanza_del_mercante
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": ["", False],
        "est": [RoomEnum.stanza_leve, True],
        "sud": ["", False],
        "ovest": ["", False]
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True

            gs.entities[EntityEnum.mercante] = Mercante()
            gs.entities[EntityEnum.scala] = Scala()
            gs.entities[EntityEnum.papiro_1] = Papiro1()
            gs.entities[EntityEnum.papiro_2] = Papiro2()
            gs.entities[EntityEnum.stivaletti] = Stivaletti()
            gs.entities[EntityEnum.chiave_arrugginita] = ChiaveArrugginita()

            return [{"text": "Vedi una mummia che ti fissa dritto negli occhi… cioè fissa è un parolone, ha solo un occhio che tra l'altro è un rubino. Ma tralasciando i dettagli, lui è un mercante e davanti a sé ha un tavolo con vari oggetti appoggiati e davanti a loro dei prezzi."}, {"photo": "https://raw.githubusercontent.com/lauraqua/PiramiRASA/main/media/image/mummia.jpeg"}] + super().describe(gs)
        
        return [{"text": "Vedi una mummia con davanti a sé un tavolo adibito a bancarella con in vendita alcuni oggetti."}] + super().describe(gs)


@dataclass
class Biblioteca(Room):
    name: ClassVar[str] = RoomEnum.biblioteca
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": [RoomEnum.stanza_dei_giochi, True],
        "est": ["", False],
        "sud": ["", False],
        "ovest": [RoomEnum.stanza_leve, True]
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True

            gs.entities[EntityEnum.vaso_1] = Vaso1()
            gs.entities[EntityEnum.vaso_2] = Vaso2()
            gs.entities[EntityEnum.vaso_3] = Vaso3()
            gs.entities[EntityEnum.vaso_4] = Vaso4()
            gs.entities[EntityEnum.vaso_5] = Vaso5()
            gs.entities[EntityEnum.pezzo_affresco] = PezzoAffresco()

            return [{"text": "Sulla destra vedi un'enorme libreria grande tutta la parete e guardando bene sembra che ci sia qualcosa sopra di essa, alla tua sinistra, invece, vedi 5 vasi in fila, chissà cosa contengono?"}] + super().describe(gs)
        
        return [{"text": "Una stanza con un'enorme libreria con qualcosa sulla cima e 5 vasi."}] + super().describe(gs)

    
@dataclass
class StanzaDeiGiochi(Room):
    name: ClassVar[str] = RoomEnum.stanza_dei_giochi
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": ["", False],
        "est": ["", False],
        "sud": [RoomEnum.biblioteca, True],
        "ovest": ["", False]
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True

            gs.entities[EntityEnum.capitan_uncino] = CapitanUncino()
            gs.entities[EntityEnum.gamba_di_legno] = GambaDiLegno()
            gs.entities[EntityEnum.sgambato] = Sgambato()
            gs.entities[EntityEnum.dadi] = Dadi()
            
            return [{"text": "Ti trovi davanti una stanza che fa invidia ai migliori casinò come Monte Carlo e Las Vegas, forse è la prima stanza adeguatamente pulita che vedi da quando sei nella piramide. All'interno trovi 3 mummie, Capitan uncino, Gamba di legno e Sgambato, che giocano a dadi con a fianco a loro un posto libero, sembra proprio stessero aspettando te!"}, {"photo": "https://raw.githubusercontent.com/lauraqua/PiramiRASA/main/media/image/stanza_dei_giochi.jpeg"}] + super().describe(gs)
        
        return [{"text": "Una stanza con un tavolo da poker in cui hai la possibilità di giocare a dadi con alcune mummie"}] + super().describe(gs)

@dataclass
class StanzaRotonda(Room):
    name: ClassVar[str] = RoomEnum.stanza_rotonda
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": [RoomEnum.stanza_del_sarcofago, True],
        "est": "",
        "sud": [RoomEnum.stanza_leve, True],
        "ovest": ""
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True

            gs.entities[EntityEnum.pulsante] = Pulsante()
            
            return [{"text": "Ti trovi in una stanza rotonda, quasi vuota se non fosse per un vecchio pulsante rosso al centro. Noti due porte, una all'opposto dell'altra."}] + super().describe(gs)
        
        return [{"text": "Una sala circolare con al centro un pulsante rosso e due porte una opposta all'altra."}] + super().describe(gs)


@dataclass
class SalaDaBagno(Room):
    name: ClassVar[str] = RoomEnum.sala_da_bagno
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": ["", False],
        "est": ["", False],
        "sud": ["", False],
        "ovest": [RoomEnum.stanza_rotonda, True]
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True

            gs.entities[EntityEnum.porta_bagno] = PortaBagno()

            return [{"text": "Senti un cattivissimo odore di acqua stagnante. Noti che c'è una porta chiusa e dei meccanismi che sembrano portare acqua in delle ciotole."}] + super().describe(gs)
        
        stato_rubino =  "a terra vedi un rubino incastrato" if EntityEnum.rubino in gs.entities and gs.entities[EntityEnum.rubino].position == RoomEnum.sala_da_bagno else "il pavimento sembra crollato"
        stato_porta = f"{stato_rubino}" if gs.entities[EntityEnum.porta_bagno].open else "una porta chiusa blocca il passaggio"
        return [{"text": f"Un bagno maleodorante, {stato_porta}"}] + super().describe(gs)
        

@dataclass
class StanzaDeiGatti(Room):
    name: ClassVar[str] = RoomEnum.stanza_dei_gatti
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": [RoomEnum.stanza_di_reclusione, False],
        "est": [RoomEnum.stanza_rotonda, True],
        "sud": [RoomEnum.stanza_leve, True],
        "ovest": ["", False]
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True

            gs.entities[EntityEnum.gatto] = Gatto()
            gs.entities[EntityEnum.enigma] = Enigma()
            
            return [{"text": "Gatti, gatti e ancora gatti! Questa deve essere per forza la stanza più importante, dato che è piena di queste creature divine, giusto? Nel muro in fondo alla stanza ci sono delle scritte particolari."}] + super().describe(gs)
        
        return [{"text": "Una stanza piena di gatti e una scritta sul muro"}] + super().describe(gs)


@dataclass
class StanzaDiReclusione(Room):
    name: ClassVar[str] = RoomEnum.stanza_di_reclusione
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": ["", False],
        "est": ["", False],
        "sud": [RoomEnum.stanza_dei_gatti, True],
        "ovest": ["", False]
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True
            
            gs.entities[EntityEnum.scritta_muro] = ScrittaMuro()

            return [{"text": "Sei entrato in una stanza quadrata e senti subito un mormorio proveniente da un angolo della camera. Ti avvicini e vedi che c'è una mummia accovacciata che guarda tutto intorno alla stanza; seguendo il suo sguardo noti che in tutti i muri e nel soffitto ci sono scritti dei “0”. Avendo ormai capito che la mummia matta continuerà a ripetere solamente “Zero…zero…zero…” e ignorare la tua presenza, decidi che forse la cosa migliore da fare in questa stanza è uscire."}] + super().describe(gs)
        
        return [{"text": "Una stanza quandrata con molti zeri dipinti sul muro e una mummia in un angolo"}] + super().describe(gs)


@dataclass
class StanzaDelSarcofago(Room):
    name: ClassVar[str] = RoomEnum.stanza_del_sarcofago
    directions: Dict[str, str] = field(default_factory=lambda: {
        "nord": ["", False],
        "est": ["", False],
        "sud": [RoomEnum.stanza_rotonda, True],
        "ovest": ["", False]
    })

    def describe(self, gs: GameState) -> str:
        if not self.visited:
            self.visited = True
            
            gs.entities[EntityEnum.sarcofago] = Sarcofago()
            gs.entities[EntityEnum.porta_dorata] = PortaDorata()
            
            return [{"text": "La prima cosa che noti appena entri è l'atmosfera tetra che circonda il grandissimo sarcofago del faraone aperto al centro della stanza. Avvicinandoti un po' noti che nel muro dietro il sarcofago c'è un enorme portone dorato, con ogni tipo di pietra preziosa incastonata e un meccanismo che lo tiene chiuso. Ispezionandolo meglio, vedi che c'è un buco per inserire una chiave."}] + super().describe(gs)
        
        return [{"text": "Una stanza con un enorme sarcofago aperto nel centro, in fondo c'è un'enorme porta dorata con una serratura e un meccanismo"}] + super().describe(gs)