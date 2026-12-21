import csv
from Tutor import Tutor
from Tutee import Tutee
from Match import Match
import pandas as pd

def read_tutees(sheet_id, sheet_name= "Sheet2"):
    tutee_list = []
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&sheet={sheet_name}"
    df = pd.read_csv(url).fillna("")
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
    df = pd.read_csv(url).fillna("")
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
    
def main():
    match = Match(
                tutor_list=read_tutors("1tgfsvlWlkrG5AFyz-wEOAKoN5qLzoDr2nm1yvFGbJo0")
                tutee_list=read_tutees("1tgfsvlWlkrG5AFyz-wEOAKoN5qLzoDr2nm1yvFGbJo0")
                max_tutees =3
            )
    tutor_list = read_tutors("1tgfsvlWlkrG5AFyz-wEOAKoN5qLzoDr2nm1yvFGbJo0")
    print_tutor(tutor_list)
    tutee_list = read_tutees("1tgfsvlWlkrG5AFyz-wEOAKoN5qLzoDr2nm1yvFGbJo0")
    print(
        Match.final_matching(match)
    )
main()