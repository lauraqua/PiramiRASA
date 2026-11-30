from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.events import SlotSet
from rasa_sdk.executor import CollectingDispatcher
import json
from .GameState import GameState
from .strings import StrEnum
    

class ActionInfo(Action):
    def name(self) -> Text:
        return "action_info"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        gs = GameState(json.loads(tracker.get_slot("game_state")))
        item = None

        entities = tracker.latest_message.get("entities", [])

        for blob in entities:
            if blob["entity"] in ["oggetto", "stanza"]:
                item = blob["value"].lower().strip()

        dispatcher.utter_message(text=gs.get_description(item))

        return [SlotSet("game_state", gs.toJSON())]


class ActionPrendi(Action):
    def name(self) -> Text:
        return "action_prendi"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        gs = GameState(json.loads(tracker.get_slot("game_state")))
        item = ""

        entities = tracker.latest_message.get("entities", [])

        for blob in entities:
            if blob["entity"] == "oggetto":
                item = blob["value"].lower().strip()

        dispatcher.utter_message(text=gs.pick_item(item))

        return [SlotSet("game_state", gs.toJSON())]


class ActionInteragisci(Action):
    def name(self) -> Text:
        return "action_interagisci"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        gs = GameState(json.loads(tracker.get_slot("game_state")))

        entities = [
            e["value"].lower().strip()
            for e in tracker.latest_message.get("entities", [])
            if e["entity"] == "oggetto"
        ]

        obj1 = entities[0] if len(entities) > 0 else None
        obj2 = entities[1] if len(entities) > 1 else None

        dispatcher.utter_message(text=gs.interact(obj1, obj2))
        
        return [SlotSet("game_state", gs.toJSON())]
                        