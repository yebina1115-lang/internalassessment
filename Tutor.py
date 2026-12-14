import csv
from datetime import datetime
from dataclasses import dataclass, field
import pandas as pd

sheet_id = "1tgfsvlWlkrG5AFyz-wEOAKoN5qLzoDr2nm1yvFGbJo0"
sheet_name = "Sheet1" 
url = f"https://google.com{sheet_id}/gviz/tq?tqx=out:csv&sheet={sheet_name}"

df = pd.read_csv(url)
print(df.head())

class Tutor:
    def __init__(self, name, email, availableDay, available_startTime, available_endTime, first_language):
        self.name = name
        self.email = email
        self.availableDay = availableDay
        self.available_endTime = available_endTime
        self.available_startTime = available_startTime
        self.first_language = first_language
    
    def read_tutors(filename):
        tutor_list = []
        with open(filename, "r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            for row in reader:
                availability = Tutor.extract_availability(row)
                tutor = Tutor(
                    name=row["1. Name"],
                    email=row["2. Email"],
                    availableDay=availability[0],
                    available_startTime=availability[1],
                    available_endTime=availability[2],
                    first_language=row["3. Language spoken other than English"]
                )
                
        return tutor_list
        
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
                
                start_time = Tutor.parse_time(start)
                end_time = Tutor.parse_time(end)
            
                availableDay.append(day)
                available_startTime.append(start_time)
                available_endTime.append(end_time)
            
        return availableDay, available_startTime, available_endTime

    def print_tutor(people_list):
        print("Tutor Information")
        for person in people_list:
            print("\nName:", person.name)
            print("Email:", person.email)
            print("First Language:", person.first_language)
            print("\nAvailability:")
            if len(person.availableDay) ==0:
                print("No availability.")
            else:
                for i in range(len(person.availableDay)):
                    print(
                        person.availableDay[i], ", ", person.available_startTime[i].strftime("%I:%M %p"), "-", person.available_endTime[i].strftime("%I:%M %p")
                    )