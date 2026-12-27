import csv
from Tutor import Tutor
from Tutee import Tutee
from Assignment import Assignment

class Match:
    def __init__(self, tutor_list, tutee_list, max_tutees=3):
        self.tutor_list = tutor_list
        self.tutee_list = tutee_list
        self.max_tutees = max_tutees
        self.matched_results = {}
        self.final_assignments = []
        self.unmatched_tutees = []
        
    def schedule_matching(self):
        self.matched_results = {tutee: [] for tutee in self.tutee_list}
        
        for tutor in self.tutor_list:
            for tutee in self.tutee_list:
                for i in range(len(tutor.availableDay)):
                    tutor_day = tutor.availableDay[i]
                    tutor_start = tutor.available_startTime[i]
                    tutor_end = tutor.available_endTime[i]
                    
                    if tutor_start is None or tutor_end is None:
                        continue
                    
                    for j in range(len(tutee.availableDay)):
                        tutee_day = tutee.availableDay[j]
                        tutee_start = tutee.available_startTime[j]
                        tutee_end = tutee.available_endTime[j]
                        
                        if tutee_start is None or tutee_end is None:
                            continue
                        if tutor_day == tutee_day:
                            start_time = max(tutor_start, tutee_start)
                            end_time = min(tutor_end, tutee_end)
                            
                            if start_time < end_time:
                                match_tuple = (tutor, tutor_day, start_time, end_time)
                                self.matched_results[tutee].append(match_tuple)
                                
        return self.matched_results
    
    def language_matching(self, tutee, candidates=None):
        pool = list(
            candidates if candidates is not None else self.matched_results.get(tutee, [])
        )
        tutee_lang = (tutee.first_language or "").strip().lower()
        
        def sort_key(match_tuple):
            tutor = match_tuple[0]
            tutor_lang = (tutor.first_language or "").strip().lower()
            if tutor_lang and tutee_lang and tutor_lang == tutee_lang:
                return 0
            return 1
        
        pool.sort(key=sort_key)
        return pool
    
    def final_matching(self):
        if not self.matched_results:
            self.schedule_matching()
            
        self.final_assignments = []
        tutor_count = {}
        
        for tutee in self.tutee_list:
            potential_matches = self.language_matching(tutee)
            assigned = False
            
            for tutor, tutor_day, start_time, end_time in potential_matches:
                if tutor not in tutor_count: 
                    tutor_count[tutor]=0
                    
                if tutor_count[tutor] >= self.max_tutees:
                    continue
                
                assignment = Assignment(
                    tutor=tutor,
                    tutee=tutee,
                    scheduledDay=tutor_day,
                    scheduled_startTime=start_time.strftime("%I:%M %p"),
                    scheduled_endTime=end_time.strftime("%I:%M %p"),
                )
                self.final_assignments.append(assignment)
                tutor_count[tutor] += 1
                assigned = True
                break
            
            if not assigned:
                pass
            
        self.identify_unmatched()
        return self.final_assignments
    
    def identify_unmatched(self):
        assigned_tutees = {a.tutee for a in self.final_assignments}
        self.unmatched_tutees = [
            tutee for tutee in self.tutee_list if tutee not in assigned_tutees
        ]
        return self.unmatched_tutees
    
    def remove_matched(self, tutor, tutee):
        self.final_assignments = [
            a
            for a in self.final_assignments
            if not (a.tutor == tutor and a.tutee == tutee)
        ]
        if tutee in self.matched_results:
            self.matched_results[tutee] = [
                m for m in self.matched_results[tutee]if m[0] != tutor
            ]
        self.identify_unmatched()
        
        
                