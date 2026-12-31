from app.services import monitor_service
from app.services import monitor_service
from app.models.incident import Incident
class FakeDB:
    

    def __init__ (self, monitor ):
       self.monitor = monitor 
       self.added = []

    def query(self , model):
        return self

    def filter(self, *conditions):
        return self 

    def first(self):
        return self.monitor

    def add(self, obj):
        self.added.append(obj)

    def flush(self):
        pass

    def commit(self):
        pass

    def rollback(self):
        pass



class FakeOwner:
    def __init__(self):
        self.email = "test@example.com"

class FakeMonitor:
    def __init__(self):
        self.id = 1
        self.url = "https://down.example"
        self.current_status = "UNKNOWN"
        self.owner = FakeOwner()


def test_first_check_down_opens_incident(monkeypatch):
    def fake_check(url):
        return {"status_code": None, "response_time_ms": None, "is_up": False, "error": "Connection refused"}  
    monkeypatch.setattr(monitor_service, "perform_monitor_check", fake_check)
    sent = []
    def fake_send(**kwargs):
        sent.append(kwargs)

    monkeypatch.setattr(monitor_service.EmailService, "send_email", fake_send)
    monitor = FakeMonitor()
    db = FakeDB(monitor)
    monitor_service.run_monitor_check(db, 1)

    assert any(isinstance(o, Incident) for o in db.added)
    assert len(sent) == 1
    assert monitor.current_status == "DOWN"



