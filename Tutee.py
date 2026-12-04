import csv
from datetime import datetime
from dataclasses import dataclass, field

class Tutee:
    def __init__(self, name, email, availableDay, available_startTime, available_endTime, first_language):
        self.name = name
        self.email = email
        self.availableDay = availableDay
        self.available_startTime = available_startTime
        self.available_endTime = available_endTime
        self.first_language = first_language
        
    def update_schedule(self, availability):
        self.availableDay = availability[0]
        self.available_startTime = availability[1]
        self.available_endTime = availability[2]
        
    def parse_time(time_string):
        if time_string=="":
            return None
        
        return datetime.strptime(
            time_string.strip(), "%I:%M %p"
        ).time()
        
    def extract_availability(row):
        availableDay = []
        available_startTime = []
        available_endTime = []
        
        weekdays = {
            "Monday": ("A. MONDAY Start Time", "B. MONDAY End Time"),
            "Tuesday": ("C. TUESDAY Start Time", "D. TUESDAY End Time"),
            "Wednesday": ("E. WEDNESDAY Start Time", "F. WEDNESDAY End Time"),
            "Thursday": ("G. THURSDAY Start Time", "H. THURSDAY End Time"),
            "Friday": ("I. FRIDAY Start Time", "J. FRIDAY End Time")
        }
        
        selected_days = [
            day.strip().lower()
            for day in row["4. Available days"].split(",")
        ]
        
        for day, columns in weekdays.items():
            if day.lower() in selected_days:
                start_column = columns[0]
                end_column = columns[1]
                
                start = row[start_column]
                end = row[end_column]
                
                start_time = Tutee.parse_time(start)
                end_time = Tutee.parse_time(end)
            
                availableDay.append(day)
                available_startTime.append(start_time)
                available_endTime.append(end_time)
            
        return availableDay, available_startTime, available_endTime