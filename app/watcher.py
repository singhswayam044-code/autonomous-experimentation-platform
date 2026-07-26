import os
import shutil
import time
import json
from datetime import datetime

import sys
sys.path.insert(0, os.path.dirname(__file__))

from significance_test import load_experiment_data, run_significance_test
from report_writer import write_experiment_report, save_report
from verify_report import verify_report

DATA_FOLDER = "data"
PROCESSED_FOLDER = "processed"
REPORTS_FOLDER = "reports"
LOGS_FOLDER = "logs"
CHECK_INTERVAL = 10

def log(message: str):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    full_message = f"[{timestamp}] {message}"
    print(full_message)

    log_file = os.path.join(LOGS_FOLDER, "watcher.log")
    with open(log_file, "a") as f:
        f.write(full_message + "\n")

def get_unprocessed_files():
    all_files = os.listdir(DATA_FOLDER)
    csv_files = [f for f in all_files if f.endswith('.csv')]
    return csv_files

def process_experiment(filename: str):
    filepath = os.path.join(DATA_FOLDER, filename)
    experiment_name = filename.replace('.csv', '')

    log(f"New experiment detected: {filename}")

    log("Loading data...")
    group_totals, group_conversions = load_experiment_data(filepath)

    log("Running significance test...")
    results = run_significance_test(group_totals, group_conversions)
    log(f"P-value: {results['p_value']:.4f} | Significant: {results['significant']}")

    log("Writing AI report...")
    report_text = write_experiment_report(results)

    log("Verifying report...")
    verification = verify_report(report_text, results)

    if verification["passed"]:
        log("Verification PASSED — report is accurate")
    else:
        log(f"Verification FAILED — {verification['summary']}")
        log("Appending verification notes to report...")
        report_text += f"\n\n---\nAUTOMATED VERIFICATION NOTE:\n{verification['summary']}"

    report_path = os.path.join(REPORTS_FOLDER, f"{experiment_name}_report.txt")
    save_report(report_text, report_path)

    processed_path = os.path.join(PROCESSED_FOLDER, filename)
    shutil.move(filepath, processed_path)
    log(f"Experiment moved to processed: {processed_path}")

    log(f"Done processing {filename}\n")

def run_watcher():
    log("Watcher started. Monitoring data folder for new experiments...")
    log(f"Checking every {CHECK_INTERVAL} seconds. Press Ctrl+C to stop.\n")

    while True:
        try:
            files = get_unprocessed_files()

            if files:
                for filename in files:
                    process_experiment(filename)
            else:
                log("No new experiments found. Waiting...")

            time.sleep(CHECK_INTERVAL)

        except KeyboardInterrupt:
            log("Watcher stopped by user.")
            break
        except Exception as e:
            log(f"ERROR processing experiment: {str(e)}")
            log("Continuing to watch for next experiment...")
            time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    run_watcher()