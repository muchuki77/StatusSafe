import os
import sys
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, PROJECT_ROOT)	
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'src'))

from synthetic_data import generate_synthetic_student

print("\n" + "=" * 55)
print("  STATUSSAFE — Synthetic Data Generation Tests")
print("=" * 55)

passed = 0
failed = 0

def check(test_name, condition, expected=True):
    global passed, failed
    status = "✅ PASS" if condition == expected else "❌ FAIL"
    if condition != expected:
        failed += 1
    else:
        passed += 1
    print(f"  {status}  {test_name}")

# test the generate_synthetic_student function
for i in range(10):
    student = generate_synthetic_student(index=i, today_str="2026-08-25")

    check(f"Test {i+1}: Student ID format", student['student_id'].startswith("stu_synth_"))
    check(f"Test {i+1}: Enrollment status", student['enrollment_status'] in ["enrolled", "not_enrolled"])
    check(f"Test {i+1}: Full time status", isinstance(student['full_time'], bool))
    check(f"Test {i+1}: SEVIS updated status", isinstance(student['sevis_updated'], bool))
    check(f"Test {i+1}: OPT end date format", student['opt_end_date'] == "" or len(student['opt_end_date']) == 10)
    check(f"Test {i+1}: Program start date format", isinstance(student['program_start_date'], str))
    check(f"Test {i+1}: OPT end date is after program start date", student['opt_end_date'] == "" or student['opt_end_date'] > student['program_start_date'])
    check(f"Test {i+1}: OPT end date is not empty then enrollment status should be 'not_enrolled'", student['opt_end_date'] == "" or student['enrollment_status'] == "not_enrolled")


# Final summary
print("\n" + "=" * 55)
print(f"  TESTS PASSED: {passed}")
print(f"  TESTS FAILED: {failed}")
print("=" * 55 + "\n")  

if failed == 0:
    print(" ✅  Synthetic data generation passed successfully! 🎉")
else:
    print(" ❌  Some synthetic data tests failed. Please review the results above. ❌")

 


