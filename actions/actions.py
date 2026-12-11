from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.events import SlotSet
from rasa_sdk.executor import CollectingDispatcher
import json
from .GameState import GameState
from .strings import EnumMsg


def dispatch_messages(dispatcher: CollectingDispatcher, messages: list):
    for msg in messages:
        if "buttons" in msg:
            dispatcher.utter_message(
                text=msg.get("text", ""),
                buttons=msg["buttons"],
                button_type=msg.get("button_type", "vertical")
            )
        elif "text" in msg:
            if not msg["text"]:
                continue

            if msg.keys() == {"text"}:
                dispatcher.utter_message(text=msg["text"])               
            else:
                dispatcher.utter_message(json_message=msg)
        else:
            dispatcher.utter_message(json_message=msg)

    
class ActionIniziaGioco(Action):
    def name(self) -> Text:
        return "action_inizia_gioco"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        gs = GameState(json.loads(tracker.get_slot("game_state")))
        
        buttons = [{"payload": '/carica_gioco{"slot":"0"}', "title": "Ricomincia da zero"}]
        for i in range(1, 4):
            if gs.save_exists(tracker.sender_id, f"{i}"):
                buttons.append({"payload": f'/carica_gioco{{"slot":"{i}"}}', "title": f"Slot {i}"})

        dispatcher.utter_message(text="Ciao! Questo è PiramiRASA e io sarò la tua guida.")
        dispatcher.utter_message(
            text="Seleziona il salvataggio",
            buttons=buttons,
            button_type="vertical"
        )

        return [SlotSet("game_state", gs.toJSON())]

    
class ActionCaricaGioco(Action):
    def name(self) -> Text:
        return "action_carica_gioco"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        gs = GameState(json.loads(tracker.get_slot("game_state")))
        
        entities = tracker.latest_message.get("entities", [])
        slot = None

        for blob in entities:
            if blob["entity"] in ["slot"]:
                slot = blob["value"].lower().strip()

        if slot is not None:
            if slot == "0":
                gs = GameState()
                dispatcher.utter_message(text=EnumMsg.gioco_azzerato)
            else:
                gs = GameState.load(tracker.sender_id, slot)
                dispatcher.utter_message(text=EnumMsg.gioco_caricato.format(slot))
            dispatch_messages(dispatcher, gs.get_description())

        return [SlotSet("game_state", gs.toJSON())]

    
class ActionSalvaGioco(Action):
    def name(self) -> Text:
        return "action_salva_gioco"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        gs = GameState(json.loads(tracker.get_slot("game_state")))

        entities = tracker.latest_message.get("entities", [])
        slot = None
        
        for blob in entities:
            if blob["entity"] in ["slot"]:
                slot = blob["value"].lower().strip()

        if slot is None:
            dispatcher.utter_message(
                text="Seleziona lo slot dove salvare il gioco",
                buttons=[
                    {"payload": '/salva_gioco{"slot":"1"}', "title": "Slot 1"},
                    {"payload": '/salva_gioco{"slot":"2"}', "title": "Slot 2"},
                    {"payload": '/salva_gioco{"slot":"3"}', "title": "Slot 3"}
                ],
                button_type="vertical"
            )
        else:
            gs.save(tracker.sender_id, slot)
            dispatcher.utter_message(text=EnumMsg.gioco_salvato.format(slot))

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

        dispatch_messages(dispatcher, gs.get_description(item))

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
            dispatcher.utter_message(json_message={"audio": "https://raw.githubusercontent.com/lauraqua/PiramiRASA/main/media/audio/FAAAH.mp3"})

        for obj in objects:
            dispatch_messages(dispatcher, gs.pick_item(obj))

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
            dispatcher.utter_message(json_message={"audio": "https://raw.githubusercontent.com/lauraqua/PiramiRASA/main/media/audio/FAAAH.mp3"})
        else:
            obj1 = objects[0] if len(objects) > 0 else None
            obj2 = objects[1] if len(objects) > 1 else None

            dispatch_messages(dispatcher, gs.interact(obj1, obj2))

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

        rooms = [
            e["value"].lower().strip()
            for e in tracker.latest_message.get("entities", [])
            if e["entity"] == "stanza"
        ]

        if len(directions) > 1 or len(rooms) > 1:
            dispatcher.utter_message(text=EnumMsg.errore_interagisci)
            dispatcher.utter_message(json_message={"audio": "https://raw.githubusercontent.com/lauraqua/PiramiRASA/main/media/audio/FAAAH.mp3"})
        else:
            dir = directions[0] if len(directions) == 1 else None
            room = rooms[0] if len(rooms) == 1 else None

            dispatch_messages(dispatcher, gs.move(direction=dir, room=room))

        return [SlotSet("game_state", gs.toJSON())]


class ActionLascia(Action):
    def name(self) -> Text:
        return "action_lascia"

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
            dispatcher.utter_message(text=EnumMsg.errore_lascia)
            dispatcher.utter_message(json_message={"audio": "https://raw.githubusercontent.com/lauraqua/PiramiRASA/main/media/audio/FAAAH.mp3"})

        for obj in objects:
            dispatch_messages(dispatcher, gs.drop_item(obj))

        return [SlotSet("game_state", gs.toJSON())]