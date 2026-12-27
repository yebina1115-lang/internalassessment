from datetime import date, datetime, timedelta
from email.message import EmailMessage
import base64
import hashlib
import time
import unicodedata
import uuid
from zoneinfo import ZoneInfo

TIME_ZONE = "America/New_York"
DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
class Assignment:
    def __init__(
        self,
        tutor,
        tutee,
        scheduledDay,
        scheduled_startTime,
        scheduled_endTime,
        scheduled_date=None,
        calendar_event_id="",
        meeting_link="",
        tutor_response="pending",
        tutee_response="pending",
        status="scheduled",
        assignment_id=None,
    ):
        self.assignment_id = assignment_id or str(uuid.uuid4())[:8]
        self.tutor =tutor
        self.tutee = tutee
        self.scheduledDay = scheduledDay
        self.scheduled_startTime = scheduled_startTime
        self.scheduled_endTime = scheduled_endTime
        self.scheduled_date = scheduled_date
        self.calendar_event_id = calendar_event_id
        self.meeting_link = meeting_link
        self.tutor_response = tutor_response
        self.tutee_response = tutee_response
        self.status = status

    def final_email(self):
        pass
    
    def _participants(self):
        return self.tutor.email, self.tutee.email
    
    def update_status(self, new_status=None):
        if new_status:
            self.status = new_status
            
    def set_start_date(self, earliest_date):
        if isinstance(earliest_date, str):
            first = date.fromisoformat(earliest_date)
        else:
            first = earliest_date

        weekday = DAYS.index(self.scheduledDay)
        self.scheduled_date = first + timedelta(
            days=(weekday - first.weekday()) % 7
        )
        
    def _date_times(self):
        tz = ZoneInfo(TIME_ZONE)
        start = datetime.strptime(self.scheduled_startTime, "%I:%M %p").time()
        end = datetime.strptime(self.scheduled_endTime, "%I:%M %p").time()
        if start >= end:
            raise ValueError("The session end must be later than its start.")
        return (datetime.combine(self.scheduled_date, start, tzinfo=tz),
                datetime.combine(self.scheduled_date, end, tzinfo=tz))

    def details(self):
        tutor_email, tutee_email = self._participants()
        return (
            f"Tutor: {self.tutor.name}\n"
            f"Tutor email: {tutor_email}\n"
            f"Tutee: {self.tutee.name}\n"
            f"Tutee email: {tutee_email}\n"
            f"Day: {self.scheduledDay}\n"
            f"Time: {self.scheduled_startTime} - {self.scheduled_endTime} (Eastern Time)\n"
            f"Start date: {self.scheduled_date:%B %d, %Y}\n"
            f"Sessions: {self.session_count}"
            f"{'weekly sessions' if self.session_count > 1 else 'session'}"
        )
        
    def create_calendar(self, calendar_service, assigned_date, session_count=1):
        """Create or reuse the calendar event; wait for its Google Meet link."""
        self.set_start_date(assigned_date)
        if session_count < 1:
            raise ValueError("At least one session is required.")
        self.session_count = session_count
        start, end = self._date_times()
        emails = self._participants()

        key = "|".join([*(e.lower() for e in emails), start.isoformat(),
                        end.isoformat(), str(session_count)])
        self.calendar_event_id = hashlib.sha256(key.encode()).hexdigest()

        event_body = {
            "id": self.calendar_event_id,
            "summary": f"Open Skies Tutoring: {self.tutor.name} & {self.tutee.name}",
            "description": self.details(),
            "start": {"dateTime": start.isoformat(), "timeZone": TIME_ZONE},
            "end": {"dateTime": end.isoformat(), "timeZone": TIME_ZONE},
            "attendees": [{"email": e} for e in emails],
            "guestsCanInviteOthers": False,
            "conferenceData": {
                "createRequest": {
                    "requestId": str(uuid.uuid4()),
                    "conferenceSolutionKey": {"type": "hangoutsMeet"}
                }
            }
        }
        if session_count > 1:
            event_body["recurrence"] = [f"RRULE:FREQ=WEEKLY;COUNT={session_count}"]

        events = calendar_service.events()
        try:
            event = events.get(calendarId="primary",
                               eventId=self.calendar_event_id).execute()
        except Exception as exc:
            if getattr(getattr(exc, "resp", None), "status", None) != 404:
                raise
            try:
                event = events.insert(calendarId="primary", body=event_body,
                                      conferenceDataVersion=1,
                                      sendUpdates="all").execute()
            except Exception as insert_exc:
                if getattr(getattr(insert_exc, "resp", None), "status", None) != 409:
                    raise
                event = events.get(calendarId="primary",
                                   eventId=self.calendar_event_id).execute()

        for _ in range(31):
            if event.get("status") == "cancelled":
                raise RuntimeError("This event was cancelled; review it in Calendar.")
            # Never email a stale schedule if the existing event was changed.
            if (datetime.fromisoformat(event["start"]["dateTime"]) != start or
                    datetime.fromisoformat(event["end"]["dateTime"]) != end or
                    {a["email"].lower() for a in event.get("attendees", [])}
                    != {e.lower() for e in emails} or
                    {frozenset(rule.removeprefix("RRULE:").split(";")) for rule in event.get("recurrence", [])}
                    != {frozenset(rule.removeprefix("RRULE:").split(";")) for rule in event_body.get("recurrence", [])}):
                raise RuntimeError("Existing Calendar event differs from this match. Review it manually.")
            link = event.get("hangoutLink") or next(
                (entry.get("uri") for entry in event.get("conferenceData", {}).get("entryPoints", [])
                 if entry.get("entryPointType") == "video"), "")
            if link:
                self.meeting_link = link
                self.status = "calendar_created"
                return True
            state = event.get("conferenceData", {}).get("createRequest", {}).get("status", {}).get("statusCode")
            if state == "failure":
                raise RuntimeError("Google Meet creation failed. Review the Calendar event.")
            time.sleep(2)
            event = events.get(calendarId="primary",
                               eventId=self.calendar_event_id).execute()
        raise TimeoutError("Google Meet is not ready yet. Rerun the same schedule later.")

    def create_meetlink(self):
        if not self.meeting_link:
            raise RuntimeError("Create the Calendar event first.")
        return self.meeting_link

    def final_email(self, gmail_service, calendar_service, sender_email):
        link = self.create_meetlink()
        events = calendar_service.events()
        event = events.get(calendarId="primary", eventId=self.calendar_event_id).execute()
        props = dict(event.get("extendedProperties", {}).get("private", {}))
        if props.get("ostFinalEmail") == "sent":
            self.status = "notified"
            return "already sent"
        if props.get("ostFinalEmail") == "sending":
            raise RuntimeError("Prior email delivery is uncertain. Check Gmail Sent before retrying.")

        message = EmailMessage()
        message["From"] = sender_email
        message["To"] = ", ".join(self._participants())
        message["Subject"] = "Open Skies Tutoring | Your Tutoring Match"
        message.set_content(
            f"Hi {self.tutor.name} and {self.tutee.name},\n\n"
            "Welcome to Open Skies Tutoring! Here are your tutoring arrangement details:\n\n"
            f"{self.details()}\n"
            f"Google Meet: {link}\n\n"
            "Please check your calendar invitation and RSVP. "
            "If you have questions or need to reschedule, reply to this email.\n\n"
            "Best,\nOpen Skies Tutoring Team"
        )
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode("ascii")

        def mark_email(state):
            props["ostFinalEmail"] = state
            events.patch(calendarId="primary", eventId=self.calendar_event_id,
                         body={"extendedProperties": {"private": props}},
                         sendUpdates="none").execute()

        mark_email("sending")
        result = gmail_service.users().messages().send(
            userId="me", body={"raw": raw}
        ).execute()
        mark_email("sent")
        self.status = "notified"
        return result["id"]