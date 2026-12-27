import base64
from copy import deepcopy
from email import message_from_bytes
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from Assignment import Assignment


class NotFound(Exception):
    resp = SimpleNamespace(status=404)


class FakeEvents:
    def __init__(self):
        self.event = None
        self.inserts = 0
        self.polls = 0

    def get(self, **kwargs):
        def execute():
            if self.event is None:
                raise NotFound()
            self.polls += 1
            if self.polls >= 1:
                self.event["hangoutLink"] = "https://meet.google.com/abc-defg-hij"
            return deepcopy(self.event)
        return SimpleNamespace(execute=execute)

    def insert(self, **kwargs):
        assert kwargs["conferenceDataVersion"] == 1
        assert kwargs["sendUpdates"] == "all"
        self.inserts += 1
        self.event = deepcopy(kwargs["body"])
        return SimpleNamespace(execute=lambda: deepcopy(self.event))

    def patch(self, **kwargs):
        self.event.update(deepcopy(kwargs["body"]))
        return SimpleNamespace(execute=lambda: deepcopy(self.event))


class FakeGmail:
    def __init__(self):
        self.sent = []
    def users(self):
        return self
    def messages(self):
        return self
    def send(self, **kwargs):
        self.sent.append(message_from_bytes(base64.urlsafe_b64decode(kwargs["body"]["raw"])))
        return SimpleNamespace(execute=lambda: {"id": "message-id"})


class WorkflowTest(unittest.TestCase):
    @patch("Assignment.time.sleep", lambda _: None)
    def test_workflow(self):
        tutor = SimpleNamespace(name="Alex", email="alex@example.com")
        tutee = SimpleNamespace(name="Sofia", email="sofia@example.com")
        a = Assignment(tutor, tutee, "Monday", "09:00 AM", "10:00 AM")
        events = FakeEvents()
        calendar = SimpleNamespace(events=lambda: events)
        gmail = FakeGmail()
        a.create_calendar(calendar, "2027-01-01", 6)
        self.assertEqual(str(a.scheduled_date), "2027-01-04")
        self.assertEqual(events.event["recurrence"], ["RRULE:FREQ=WEEKLY;COUNT=6"])
        self.assertEqual(events.event["start"]["dateTime"], "2027-01-04T09:00:00-05:00")
        self.assertEqual(a.final_email(gmail, calendar, "organizer@example.com"), "message-id")
        msg = gmail.sent[0]
        self.assertIn("alex@example.com", msg["To"])
        self.assertIn("sofia@example.com", msg["To"])
        body = msg.get_payload(decode=True).decode()
        for item in ("Alex", "Sofia", "January 04, 2027", "Monday", "09:00 AM", a.meeting_link):
            self.assertIn(item, body)
        # Re-run with a newly created Assignment.
        b = Assignment(tutor, tutee, "Monday", "09:00 AM", "10:00 AM")
        b.create_calendar(calendar, "2027-01-01", 6)
        self.assertEqual(b.final_email(gmail, calendar, "organizer@example.com"), "already sent")
        self.assertEqual(events.inserts, 1)
        self.assertEqual(len(gmail.sent), 1)
        events.event["extendedProperties"]["private"]["ostFinalEmail"] = "sending"
        with self.assertRaisesRegex(RuntimeError, "uncertain"):
            b.final_email(gmail, calendar, "organizer@example.com")
        self.assertEqual(len(gmail.sent), 1)

if __name__ == "__main__":
    unittest.main()
