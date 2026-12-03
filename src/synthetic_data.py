# we are writing a function that will generate synthetic data/ fake students for training purposes. 
import random
from datetime import date, timedelta
from rules_engine import parse_iso_date, process_batch, evaluate_rules
import pandas as pd
import csv
from collections import Counter

# Set seed for reproducibility
random.seed(42)  # Set a seed for reproducibility

def weighted_choice(options, weights):
     """
     pick one from a list,  respecting given weights.
     """
     result = random.choices(options, weights=weights, k=1)
     return result[0]  


# write a function that generates synthetic data based on days until end of OPT
def days_until_end_of_opt():
    """
    Generate synthetic data for days until end of OPT.
    """
    bucket_options = ["grace_period_exceeded", "expired", "within_grace_period", "safe"]
    bucket_weights = [0.4, 0.1, 0.35, 0.15] # weights for each bucket
    chosen_bucket = weighted_choice(bucket_options, bucket_weights)

    if chosen_bucket == "grace_period_exceeded":
        result =  random.randint(-120, -61)
    elif chosen_bucket == "expired":
        result = random.randint(-60,-1)
    elif chosen_bucket == "within_grace_period":
        result = random.randint(0, 60)
    else:
        result = random.randint(61,90)

    return {"chosen_bucket": chosen_bucket, "days": result}

# tally = {}
# for i in range(1000):
#     final_result = days_until_end_of_opt()
#     tally[final_result['chosen_bucket']] = tally.get(final_result['chosen_bucket'], 0) + 1
#     #print(f"{final_result['chosen_bucket']} : {final_result['days']} days until end of OPT")
# print(tally)

#  write a fuction that generates the opt date as a date based on the days until end of OPT
def generate_opt_end_date(today_str):
    """
    Generate synthetic data for OPT end date based on days until end of OPT.
    """
    today_date = parse_iso_date(today_str, "today")
    offset_info = days_until_end_of_opt() # generate a dictionary -> {"chosen_bucket": chosen_bucket, "days": result}
    offset = timedelta(days=offset_info['days']) 
    new_date = today_date + offset
    return {"chosen_bucket": offset_info['chosen_bucket'], 
            "days": offset_info['days'],
            "opt_end_date": new_date.isoformat()}

# for i in range(10):
#     combined_results = generate_opt_end_date("2026-08-25")
#     print(combined_results)

# enrollment status generation function
def generate_enrollment_status():
    """
    Generate a synthetic data for 50% students enrolled and 50% students not enrolled
    """
    enrolment_options = ["enrolled", "not_enrolled"]
    enrolment_weights = [0.5, 0.5]  

    return (weighted_choice(enrolment_options, weights=enrolment_weights))

# for i in range(10):
#     enrolment_results = generate_enrollment_status()
#     print(enrolment_results)


# full time 
def generate_full_time():
    """
    Generate synthetic full time status; 50 % true and 50% false
    """
    fulltime_options = [True, False]
    fulltime_weights = [0.5, 0.5]

    return(weighted_choice(fulltime_options, weights=fulltime_weights))

# for i in range(10):
#     full_time_results = generate_full_time()
#     print(full_time_results)

# generate synthetic SEVIS updated status; 70% false and 30% true if on OPT AND 70% true and 30% false if not on OPT
def generate_sevis_updated(is_on_opt):
    """
    Generate synthetic SEVIS updated status; 70% false and 30% true if on OPT AND 70% true and 30% false if not on OPT
    """
    if is_on_opt:
        sevis_weights = [0.7, 0.3] # 70% false and 30% true if on OPT
    else:           
        sevis_weights = [0.3, 0.7] # 30% false and 70% true if not on OPT
    sevis_options = [False, True]

    return weighted_choice(sevis_options, weights=sevis_weights)
# tally = {}
# for i in range(1000):
#     sevis_results = generate_sevis_updated(is_on_opt=True)
#     tally[sevis_results] = tally.get(sevis_results, 0) + 1
# print(tally)

# tally_b = {}
# for i in range(1000):
#     sevis_results = generate_sevis_updated(is_on_opt=False)
#     tally_b[sevis_results] = tally_b.get(sevis_results, 0) + 1
# print(tally_b)


# Student ID generation function
def generate_student_id(index):
    return f"stu_synth_{index:04d}"


# Generate a program start date
def generate_program_start_date(today_str):
    """
    Generate synthetic program start date based on a random offset from today.
    """
    today_date = parse_iso_date(today_str, "today")
    offset_days = random.randint(-1460, -180)  # Random offset between 4 years ago and today 
    # assuming that students can start their program anytime in the last 4 years
    program_start_date = today_date + timedelta(days=offset_days)
    return program_start_date.isoformat()   

# print(generate_program_start_date("2026-08-25"))
# for i in range(10):
#     program_start_date = generate_program_start_date("2026-08-25")
#     print(program_start_date)   

def generate_synthetic_student(index, today_str):
    """ 
    Generates a synthetic student record.
    """
    # 1. decide OPT presence (weighted_choice, 35/65)
    bucket_weights = [0.35, 0.65]  # 35% on OPT, 65% not on OPT
    bucket_options = ["on_opt", "not_on_opt"]
    chosen_bucket = weighted_choice(bucket_options, weights=bucket_weights)
    # 2. if on OPT:
    if chosen_bucket == "on_opt":
        #enrollment_status = "not_enrolled"  (forced)
        enrollment_status = "not_enrolled"  # forced
        #generate day-count + opt_end_date (generate_opt_end_date)
        opt_info = generate_opt_end_date(today_str)
        opt_end_date = opt_info["opt_end_date"]

        #sevis_updated = generate_sevis_updated(is_on_opt=True)
        sevis_updated = generate_sevis_updated(is_on_opt=True)
    else:
        #enrollment_status = generate_enrollment_status()  (free 50/50)
        enrollment_status = generate_enrollment_status()
        opt_end_date = ""
        sevis_updated = generate_sevis_updated(is_on_opt=False)
    # 3.full_time = generate_full_time()
    full_time = generate_full_time()
    # 4.program_level = generate_program_level()
    program_level = weighted_choice(["undergraduate", "graduate"], weights=[0.5, 0.5])
    # 5.program_start_date = generate_program_start_date(today_str)
    program_start_date = generate_program_start_date(today_str)
    # 6.student_id = generate_student_id(index)
    student_id = generate_student_id(index)
    # 7.assemble and return the dict
    return {
        "student_id": student_id,
        "today": today_str,
        "enrollment_status": enrollment_status,
        "full_time": full_time,
        "program_level": program_level,
        "program_start_date": program_start_date,
        "opt_end_date": opt_end_date,
        "sevis_updated": sevis_updated}

# create a function that generates a list of synthetic students
batch = [generate_synthetic_student(i, "2026-08-25") for i in range(500)]
#print(batch[:500])  
# print the first 500 students  and then write the entire batch to a csv file
def export_batch_to_csv(batch, filename='synthetic_students.csv'):
    """
    Export a batch of synthetic student records to a CSV file.
    """
    with open(filename, mode='w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=batch[0].keys())
        writer.writeheader()
        writer.writerows(batch)
export_batch_to_csv(batch, filename='synthetic_students.csv')

# write a fubction that converts  the True/False 
with open('synthetic_students.csv', 'r') as f: 
    reader = csv.DictReader(f)
    rows = list(reader)
    
output = process_batch(rows)
#print(output["summary"])
    
# tally per rule trigger counts
rule_trigger_counts = Counter()
for row in rows:
    result = evaluate_rules(row)
    for rule in result["rule_results"]:
        if rule["status"] == "Triggered":
            rule_trigger_counts[rule["rule_id"]] += 1
print(rule_trigger_counts)


# shuffle the batch and write to a new csv file
random.shuffle(batch)
export_batch_to_csv(batch, filename='synthetic_students_shuffled.csv')

# split the data into training and testing sets (80/20 split) and write to separate csv files
split_index = int(len(batch) * 0.8)
train_set = batch[:split_index]
test_set = batch[split_index:]
export_batch_to_csv(train_set, filename='synthetic_students_train.csv')
export_batch_to_csv(test_set, filename='synthetic_students_test.csv')   
print(f"Training set size: {len(train_set)}, Testing set size: {len(test_set)}")

# tally per rule trigger counts for training and testing sets
train_rule_trigger_counts = Counter()
test_rule_trigger_counts = Counter()        
for row in train_set:
    result = evaluate_rules(row)
    for rule in result["rule_results"]:
        if rule["status"] == "Triggered":
            train_rule_trigger_counts[rule["rule_id"]] += 1
for row in test_set:
    result = evaluate_rules(row)
    for rule in result["rule_results"]:
        if rule["status"] == "Triggered":
            test_rule_trigger_counts[rule["rule_id"]] += 1
print("Training set rule trigger counts:", train_rule_trigger_counts)
print("Testing set rule trigger counts:", test_rule_trigger_counts) 


# run process batch on the training set and print the summary
train_output = process_batch(train_set)
print("TRAIN:", train_output["summary"])
test_output = process_batch(test_set)
print("TEST:", test_output["summary"])
      
      
      












