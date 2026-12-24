# Task 2: Data File Parser Package and CLI

## Project Description

This project is developed using Python to read and validate tea leaf delivery records from KL3 files.

The program processes all 32 files from the exports folder using a loop. It checks records for formatting errors, invalid grower codes, incorrect quantities, checksums and other validation issues. Valid records are stored in `good_lines.csv`, while invalid records and their reasons are stored in `broken_lines.csv`.

The program also checks file headers and record counts to identify possible file-level issues. To run the project, open the terminal in the project directory and execute `python main.py`.

In the current execution, the program identified 1,738 good records and 61 broken records.