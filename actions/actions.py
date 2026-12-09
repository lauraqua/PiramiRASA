from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.events import SlotSet
from rasa_sdk.executor import CollectingDispatcher
import json
from .GameState import GameState
from .strings import StrEnum, EnumMsg
    
from .Room import Room, StanzaVuota, StanzaLeve


class ActionIniziaGioco(Action):
    def name(self) -> Text:
        return "action_inizia_gioco"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        gs = GameState(json.loads(tracker.get_slot("game_state")))

        if gs.isGameStarted():
            gs = GameState()

        dispatcher.utter_message(text="Ciao! Questo è PiramiRASA e io sarò la tua guida.")
        for msg in gs.move():
            dispatcher.utter_message(text=msg["text"]) if "text" in msg else dispatcher.utter_message(json_message=msg)
        dispatcher.utter_message(json_message={"audio": "https://samplelib.com/mp3/sample-3s.mp3"})

        return [SlotSet("game_state", gs.toJSON())]
    

class ActionInfo(Action):
    def name(self) -> Text:
        return "action_info"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        gs = GameState(json.loads(tracker.get_slot("game_state")))

        entities = tracker.latest_message.get("entities", [])
        item = None

        for blob in entities:
            if blob["entity"] in ["oggetto", "stanza"]:
                item = blob["value"].lower().strip()

        for msg in gs.get_description(item):
            dispatcher.utter_message(text=msg["text"]) if "text" in msg else dispatcher.utter_message(json_message=msg)

        return [SlotSet("game_state", gs.toJSON())]


class ActionPrendi(Action):
    def name(self) -> Text:
        return "action_prendi"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        gs = GameState(json.loads(tracker.get_slot("game_state")))

        objects = [
            e["value"].lower().strip()
            for e in tracker.latest_message.get("entities", [])
            if e["entity"] == "oggetto"
        ]

        if len(objects) == 0:
            dispatcher.utter_message(text=EnumMsg.errore_prendi)
            dispatcher.utter_message(json_message={"audio": "https://github.com/lauraqua/PiramiRASA/blob/main/media/audio/FAAAH.mp3?raw=true"})

        for obj in objects:
            for msg in gs.pick_item(obj):
                dispatcher.utter_message(text=msg["text"]) if "text" in msg else dispatcher.utter_message(json_message=msg)


        return [SlotSet("game_state", gs.toJSON())]


class ActionInteragisci(Action):
    def name(self) -> Text:
        return "action_interagisci"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        gs = GameState(json.loads(tracker.get_slot("game_state")))

        objects = [
            e["value"].lower().strip()
            for e in tracker.latest_message.get("entities", [])
            if e["entity"] == "oggetto"
        ]

        if len(objects) == 0 or len(objects) > 2:
            dispatcher.utter_message(text=EnumMsg.errore_interagisci)
            dispatcher.utter_message(json_message={"audio": "https://github.com/lauraqua/PiramiRASA/blob/main/media/audio/FAAAH.mp3"})
        else:
            obj1 = objects[0] if len(objects) > 0 else None
            obj2 = objects[1] if len(objects) > 1 else None

            for msg in gs.interact(obj1, obj2):
                dispatcher.utter_message(text=msg["text"]) if "text" in msg else dispatcher.utter_message(json_message=msg)

        return [SlotSet("game_state", gs.toJSON())]


class ActionVai(Action):
    def name(self) -> Text:
        return "action_vai"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        gs = GameState(json.loads(tracker.get_slot("game_state")))

        directions = [
            e["value"].lower().strip()
            for e in tracker.latest_message.get("entities", [])
            if e["entity"] == "direzione"
        ]

        if len(directions) != 1:
            dispatcher.utter_message(text=EnumMsg.errore_interagisci)
            dispatcher.utter_message(json_message={"audio": "https://github.com/lauraqua/PiramiRASA/blob/main/media/audio/FAAAH.mp3"})
        else:
            for msg in gs.move(directions[0]):
                dispatcher.utter_message(text=msg["text"]) if "text" in msg else dispatcher.utter_message(json_message=msg)
        
        return [SlotSet("game_state", gs.toJSON())]
                        