import json

class CRUD:
    def __init__(self):
        self.handle()
        self.event = {
            "route_key": "/dashboard",
            "body": """{"name":"bob"}"""
        }

    def get_event(self) -> dict:
        return self.event

    def handle(self):
        raise Exception("must implement")

    def get(self):
        pass

    def put(self):
        pass


class WsCrudWrapper(CRUD):
    def __init__(self):
        super().__init__()
        self.ws_event = {
            "route": self.event.get("route_key"),
            "body": json.loads(self.event.get("body", ""))
        }

    def get_event(self) -> dict:
        return self.ws_event

    def handle(self):
        print("WS handle")


class R(WsCrudWrapper):
    def __init__(self):
        super().__init__()

    def handle(self):
        print("WOOT!")

    def get(self):
        print(self.event) # core event
        print(self.get_event()) # ws adapted event


def doCrud(s: CRUD):
    s.get()
    s.put()


if __name__ == "__main__":
    a = R()
    doCrud(a)
