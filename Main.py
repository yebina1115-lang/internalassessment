import csv
from Tutor import Tutor
from Tutee import Tutee
from Match import Match
from Assignment import Assignment
from GoogleServices import get_google_services
import pandas as pd

def read_tutees(sheet_id, sheet_name= "Sheet2"):
    tutee_list = []
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&sheet={sheet_name}"
    df = pd.read_csv(url, dtype=str, keep_default_na=False)
    for row in df.to_dict(orient="records"):
        availability = Tutee.extract_availability(row)
        tutee = Tutee(
            name=row["1. Name"],
            email=row["2. Email"],
            availableDay=availability[0],
            available_startTime=availability[1],
            available_endTime=availability[2],
            first_language=row["3. Language spoken other than English"]
        )  
        tutee_list.append(tutee)     
    return tutee_list
 
def print_tutee(people_list):
    print("<<Tutee Information>>")
    for person in people_list:
        print("\nName:", person.name)
        print("Email:", person.email)
        print("First Language:", person.first_language)
        print("Availability:")
        if len(person.availableDay) ==0:
            print("No availability.")
        else:
            for i in range(len(person.availableDay)):
                print(
                    person.availableDay[i], ", ", person.available_startTime[i].strftime("%I:%M %p"), "-", person.available_endTime[i].strftime("%I:%M %p")
                )
                
def read_tutors(sheet_id, sheet_name= "Sheet1"):
    tutor_list = []
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&sheet={sheet_name}"
    df = pd.read_csv(url, dtype=str, keep_default_na=False)
    for row in df.to_dict(orient="records"):
        availability = Tutor.extract_availability(row)
        tutor = Tutor(
            name=row["1. Name"],
            email=row["2. Email"],
            availableDay=availability[0],
            available_startTime=availability[1],
            available_endTime=availability[2],
            first_language=row["3. Language spoken other than English"]
        )  
        tutor_list.append(tutor)     
    return tutor_list
 
def print_tutor(people_list):
    print("<<Tutor Information>>")
    for person in people_list:
        print("\nName:", person.name)
        print("Email:", person.email)
        print("First Language:", person.first_language)
        print("Availability:")
        if len(person.availableDay) ==0:
            print("No availability.")
        else:
            for i in range(len(person.availableDay)):
                print(
                    person.availableDay[i], ", ", person.available_startTime[i].strftime("%I:%M %p"), "-", person.available_endTime[i].strftime("%I:%M %p")
                )  

def print_matches(match):
    print("\n<<Matched Tutors and Tutees>>")
    print("Total matched:", len(match.final_assignments))
    
    for assignment in match.final_assignments:
        print("\nTutor:", assignment.tutor.name)
        print("Tutee:", assignment.tutee.name)
        print("Day:", assignment.scheduledDay)
        print("Time:", assignment.scheduled_startTime, "-", assignment.scheduled_endTime)
        
def print_unmatched(match):
    print("\n<<Unmatched Tutees>>")
    print("Total unmatched:", len(match.unmatched_tutees))
    
    if len(match.unmatched_tutees)==0:
        print("All tutees have been matched.")
        
    else:
        for tutee in match.unmatched_tutees:
            print("-", tutee.name)
    
def print_details(match, earliest_date, session_count):
    print ("\n<<Review Tutoring Invitations>>")
    for assignment in match.final_assignments:
        assignment.set_start_date(earliest_date)
        assignment.session_count = session_count
        start, _ = assignment._date_times()
        
        print("\n" + assignment.details())

def main():
    sheet_id = "1tgfsvlWlkrG5AFyz-wEOAKoN5qLzoDr2nm1yvFGbJo0"
    tutor_list = read_tutors(sheet_id)
    tutee_list = read_tutees(sheet_id)
    match = Match(
                tutor_list=tutor_list,
                tutee_list=tutee_list,
                max_tutees=3
            )
    
    match.schedule_matching()
    match.final_matching()
    
    print_tutor(tutor_list)
    print_tutee(tutee_list)
    print_matches(match)
    print_unmatched(match)
    
    earliest_date = input(
        "\nEarliest tutoring start date (YYYY-MM-DD): "
    ).strip()
    
    session_count = int(input("Number of weekly session: "))
    sender_email = input("Organizer's Gmail address: ").strip()
    print_details(match, earliest_date, session_count)
    
    calendar_service, gmail_service = get_google_services()
    for assignment in match.final_assignments:
        try:
            assignment.create_calendar(
                calendar_service,
                earliest_date,
                session_count
            )
            print("Google Meet:", assignment.create_meetlink())
            result = assignment.final_email(
                gmail_service,
                calendar_service,
                sender_email
            )
            
            print(f"{assignment.tutor.name} & "
                  f"{assignment.tutee.name}: {result}")
    
        except Exception as error:
            print(f"Needs review: {assignment.tutor.name} & "
                  f"{assignment.tutee.name}: {error}")
    
if __name__ == "__main__":  
    main()