from datetime import datetime
import unicodedata
import uuid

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
        
    def confirmation_email(self):
        pass

    def final_email(self):
        pass

    def update_status(self, new_status=None):
        if new_status:
            self.status = new_status

    def create_calendar(self, calendar_service, assigned_date: str) -> bool:
        self.scheduled_date = datetime.strptime(assigned_date, "%Y-%m-%d")
        return False

    def create_meetlink(self) -> str:
        return self.meeting_link

    def export_csv(self) -> bool:
        return False