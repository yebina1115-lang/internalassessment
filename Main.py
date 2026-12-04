import csv
from Tutor import Tutor
from Tutee import Tutee

def read_tutees(filename):
        tutee_list = []
        with open(filename, "r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            for row in reader:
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
    tutor_list = read_tutors("tutor.csv")
    tutee_list = read_tutees("tutee.csv")

    print_tutor(tutor_list)
    print("\n")
    print_tutee(tutee_list)
    
main()