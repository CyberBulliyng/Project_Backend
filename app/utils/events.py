
events_listeners = {}

def publish_event(event_name: str, data: dict):
    if event_name in events_listeners:
        for listener in events_listeners[event_name]:
            listener(data)

def subscribe(event_name: str, listener):
    if event_name not in events_listeners:
        events_listeners[event_name] = []
    events_listeners[event_name].append(listener)