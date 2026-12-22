from enum import Enum

class EntityEnum(str, Enum):
    inventario = "inventario"
    # Stanza 0
    biglietto = "biglietto"
    chiave = "chiave"
    porta = "porta"
    cassa = "cassa"
    mattone = "mattone"
    # Stanza 1
    leva_rossa = "leva rossa"
    leva_gialla = "leva gialla"
    leva_blu = "leva blu"
    spada = "spada"
    # Stanza 2
    mercante = "mercante"
    scala = "scala"
    papiro_1 = "papiro 1"
    papiro_2 = "papiro 2"
    stivaletti = "stivaletti"
    chiave_arrugginita = "chiave arrugginita"
    # Stanza 3
    vaso_1 = "vaso 1"
    vaso_2 = "vaso 2"
    vaso_3 = "vaso 3"
    vaso_4 = "vaso 4"
    vaso_5 = "vaso 5"
    pezzo_affresco = "pezzo affresco"
    # Stanza 4 
    capitan_uncino = "capitan uncino"
    gamba_di_legno = "gamba di legno"
    sgambato = "sgambato"
    dadi = "dadi"
    # Stanza 5
    pulsante = "pulsante"
    # Stanza 6
    porta_bagno = "porta bagno"
    rubino = "rubino"
    # Stanza 7
    gatto = "gatto"
    enigma = "enigma"
    # Stanza 8
    pazzo = "pazzo"
    scritta_muro = "scritta sul muro"
    # Stanza 9
    sarcofago = "sarcofago"
    porta_dorata = "porta dorata"

class RoomEnum(str, Enum):
    stanza_vuota = "Stanza vuota"
    stanza_leve = "Stanza delle leve"
    stanza_del_mercante = "Stanza del Mercante"
    biblioteca = "Biblioteca"
    stanza_dei_giochi = "Stanza dei giochi"
    stanza_rotonda = "Stanza rotonda"
    sala_da_bagno = "Sala da bagno"
    stanza_dei_gatti = "Stanza dei gatti"
    stanza_di_reclusione = "Stanza di reclusione"
    stanza_del_sarcofago = "Stanza del sarcofago"

class EnumMsg(str, Enum):
    errore_direzione = "Non ho capito in quale direzione ti vuoi muovere. Riprova."
    errore_interagisci = "Non ho capito con quali oggetti vuoi interagire. Riprova."
    errore_prendi = "Non ho capito cosa vuoi prendere. Che vuoi prendermi in giro?"
    errore_lascia = "Non ho capito cosa vuoi lasciare. Che vuoi prendermi in giro?"
    gioco_salvato = "Gioco salvato con successo nello slot {}!"
    gioco_caricato = "Slot {} caricato con successo!"
    gioco_azzerato = "Gioco azzerato con successo!"
    interazione_mancante = 'Non esiste un\'interazione tra "{}" e "{}".'