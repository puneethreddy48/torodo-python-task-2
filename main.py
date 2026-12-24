
import csv
import re
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP

BASE_DIR = Path(__file__).resolve().parent
EXPORTS_DIR = BASE_DIR / "exports"
GROWERS_FILE = BASE_DIR / "growers.csv"

GOOD_FILE = BASE_DIR / "good_lines.csv"
BROKEN_FILE = BASE_DIR / "broken_lines.csv"


def calculate_checksum(body):
    value = 0

    for char in body:
        value ^= ord(char)

    return f"{value:02X}"


def load_growers():
    growers = {}

    with open(GROWERS_FILE, "r", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for row in reader:
            growers[row["grower_code"].upper()] = row["status"].lower()

    return growers


def get_number(value):
    return Decimal(value.replace(",", "."))


def validate_record(line, unit, growers, used_tokens):
    parts = line.split("|")

    if len(parts) != 9:
        return None, "malformed"

    body = line.rsplit("|", 1)[0]
    checksum = parts[8].upper()

    if not re.fullmatch(r"[0-9A-Fa-f]{2}", parts[8]):
        return None, "bad_checksum"

    if calculate_checksum(body) != checksum:
        return None, "bad_checksum"

    token = parts[1]
    grower = parts[2].upper()
    time = parts[3]
    quantity_text = parts[4]
    flc_text = parts[5]
    moisture_text = parts[6]
    leaf_type = parts[7]

    if not re.fullmatch(r"\d{4}", token):
        return None, "malformed"

    if not re.fullmatch(r"G\d{4}", grower):
        return None, "malformed"

    if not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", time):
        return None, "malformed"

    number_pattern = r"\d+(?:[.,]\d+)?"

    if not re.fullmatch(number_pattern, quantity_text):
        return None, "malformed"

    if not re.fullmatch(number_pattern, flc_text):
        return None, "malformed"

    if not re.fullmatch(number_pattern, moisture_text):
        return None, "malformed"

    if leaf_type not in ("C", "S"):
        return None, "malformed"

    if token in used_tokens:
        return None, "duplicate_token"

    used_tokens.add(token)

    if grower not in growers:
        return None, "unknown_grower"

    if growers[grower] == "left":
        return None, "inactive_grower"

    quantity = get_number(quantity_text)
    flc = get_number(flc_text)
    moisture = get_number(moisture_text)

    if unit == "LB":
        quantity = (quantity * Decimal("0.4536")).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

    if quantity < Decimal("0.50") or quantity > Decimal("120.00"):
        return None, "qty_out_of_range"

    if leaf_type == "C":
        if flc < Decimal("40.0") or flc > Decimal("95.0"):
            return None, "flc_out_of_range"
    else:
        if flc < Decimal("30.0") or flc > Decimal("90.0"):
            return None, "flc_out_of_range"

    if moisture < Decimal("0.5") or moisture > Decimal("20.0"):
        return None, "moisture_out_of_range"

    parts[2] = grower
    parts[4] = str(quantity.quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    ))
    parts[8] = checksum

    return "|".join(parts), None


def process_file(file_path, growers, good_records, bad_records):
    accepted = {}
    used_tokens = set()

    headers = {}
    end_count = None
    record_count = 0
    ignored_lines = 0

    with open(file_path, "r", encoding="utf-8-sig") as file:
        lines = file.readlines()

    for line_number, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()

        if not line:
            continue

        if line.startswith("#"):
            parts = line.split(maxsplit=1)

            if len(parts) == 2:
                headers[parts[0]] = parts[1]

                if parts[0] == "#END":
                    try:
                        end_count = int(parts[1])
                    except ValueError:
                        end_count = None

            continue

        line_type = line.split("|", 1)[0]

        if line_type == "R":
            record_count += 1

            if "R" not in line:
                ignored_lines += 1
                continue

            unit = headers.get("#UNIT", "")

            if unit not in ("KG", "LB"):
                bad_records.append([
                    file_path.name,
                    line_number,
                    line,
                    "malformed"
                ])
                continue

            token = line.split("|")[1] if "|" in line else ""

            cleaned_record, reason = validate_record(
                line, unit, growers, used_tokens
            )

            if reason:
                bad_records.append([
                    file_path.name,
                    line_number,
                    line,
                    reason
                ])
            else:
                accepted[token] = [
                    file_path.name,
                    line_number,
                    cleaned_record
                ]

        elif line_type == "X":
            parts = line.split("|")

            if len(parts) >= 2:
                token = parts[1]

                if token in accepted:
                    original = accepted.pop(token)

                    bad_records.append([
                        original[0],
                        original[1],
                        original[2],
                        "cancelled"
                    ])

        elif "|" in line:
            ignored_lines += 1

    good_records.extend(accepted.values())

    warnings = []

    if "#END" not in headers:
        warnings.append("Truncated file: missing #END")

    elif end_count != record_count:
        warnings.append(
            f"Count mismatch: #END says {end_count}, "
            f"found {record_count} R lines"
        )

    if headers.get("#KL3") != "2.1":
        warnings.append("Missing or incorrect KL3 version header")

    return record_count, ignored_lines, warnings


def save_csv(filename, headers, records):
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(headers)
        writer.writerows(records)


def main():
    growers = load_growers()

    good_records = []
    bad_records = []

    files = sorted(EXPORTS_DIR.glob("*.kl3"))

    print("TASK 2: DATA FILE PARSER")
    print("-" * 45)
    print("Total files found:", len(files))

    total_lines = 0
    total_ignored = 0

    for file_path in files:
        print("\nReading:", file_path.name)

        record_count, ignored, warnings = process_file(
            file_path,
            growers,
            good_records,
            bad_records
        )

        total_ignored += ignored

        line_count = sum(
            1 for line in open(
                file_path, "r", encoding="utf-8-sig"
            ) if line.strip()
        )

        total_lines += line_count

        print("Number of lines:", line_count)
        print("R records:", record_count)

        for warning in warnings:
            print("WARNING:", warning)

    save_csv(
        GOOD_FILE,
        ["Filename", "Line Number", "Record"],
        good_records
    )

    save_csv(
        BROKEN_FILE,
        ["Filename", "Line Number", "Record", "Reason"],
        bad_records
    )

    print("\n" + "-" * 45)
    print("PROCESSING COMPLETED")
    print("Files processed:", len(files))
    print("Total lines:", total_lines)
    print("Ignored lines:", total_ignored)
    print("Good records:", len(good_records))
    print("Broken records:", len(bad_records))
    print("Created: good_lines.csv")
    print("Created: broken_lines.csv")


if __name__ == "__main__":
    main()
