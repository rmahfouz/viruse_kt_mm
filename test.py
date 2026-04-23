
import csv
import re
from datetime import datetime
from pathlib import Path


import os
print("Current working directory:", os.getcwd())


from pathlib import Path
INPUT_DIR = "viral_texts"
print(list(Path(INPUT_DIR).glob("*.txt")))