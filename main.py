import csv
import re
from datetime import datetime
from pathlib import Path
import os # Added import os

INPUT_DIR = "viral_texts"
OUTPUT_FILE = "viral_redcap_import.csv"

# Create the INPUT_DIR if it doesn't exist
if not os.path.exists(INPUT_DIR):
    os.makedirs(INPUT_DIR)
    print(f"Created directory: {INPUT_DIR}/")
else:
    print(f"Directory already exists: {INPUT_DIR}/")

date_pattern = re.compile(r"(\d{2}/\d{2}/\d{2})")

cmv_titer_pattern = re.compile(
    r"CMV DNA \(IU/mL\):\s*([\d\.]+)",
    re.IGNORECASE
)

bk_titer_pattern = re.compile(
    r"BK.*\(IU/mL\):\s*([\d\.]+)",
    re.IGNORECASE
)

records = []

for txt_file in sorted(Path(INPUT_DIR).glob("*.txt")):

    study_id = int(txt_file.stem) # Extract study_id from filename
    cmv_instance = 1
    bk_instance = 1
    current_date = None

    print(f"Processing study_id={study_id}, file={txt_file.name}")

    with open(txt_file, "r") as file:
        for line in file:

            date_match = date_pattern.search(line);
            if date_match:
                current_date = datetime.strptime(
                    date_match.group(1), "%m/%d/%y"
                ).strftime("%Y-%m-%d")

            cmv_match = cmv_titer_pattern.search(line)
            if cmv_match and current_date:
                print(f"  CMV detected: {current_date}, {cmv_match.group(1)}")
                records.append({
                    "study_id": study_id,
                    "redcap_repeat_instrument": "cmv_titer_log",
                    "redcap_repeat_instance": cmv_instance,
                    "cmv_date": current_date,
                    "cmv_titer": cmv_match.group(1),
                    "bk_date": "",
                    "bk_titer": "",
                    "bk_positive": "",
                    "cmv_titer_log_complete": "2",
                    "bk_titer_log_complete": ""
                });
                cmv_instance += 1

            bk_match = bk_titer_pattern.search(line)
            if bk_match and current_date:
                records.append({
                    "study_id": study_id,
                    "redcap_repeat_instrument": "bk_titer_log",
                    "redcap_repeat_instance": bk_instance,
                    "cmv_date": "",
                    "cmv_titer": "",
                    "bk_date": current_date,
                    "bk_titer": bk_match.group(1),
                    "bk_positive": "1",
                    "cmv_titer_log_complete": "",
                    "bk_titer_log_complete": "2"
                });
                bk_instance += 1

with open(OUTPUT_FILE, "w", newline="") as csvfile:
    fieldnames = [
        "study_id",
        "redcap_repeat_instrument",
        "redcap_repeat_instance",
        "cmv_date",
        "cmv_titer",
        "bk_date",
        "bk_titer",
        "bk_positive",
        "cmv_titer_log_complete",
        "bk_titer_log_complete"
    ]
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(records)

print(f"✅ REDCap import file created: {OUTPUT_FILE}")
print(f"✅ Total rows written: {len(records)}")
