"""PC Box Manager: keep a list of Pokemon in a fixed-length text file.

Menu-driven program with Add, View, Search, Update and Delete.

Each record is exactly 39 characters long:
    ID (6)  |  Name (20)  |  Type (10)  |  Level (3)
"""

import os

# The data file sits in the same folder as this script.
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pcbox_data.txt")

ID_WIDTH = 6
NAME_WIDTH = 20
TYPE_WIDTH = 10
LEVEL_WIDTH = 3


# ---------- Fixed-length helpers ----------

def pad(text, width):
    """Cut text to the given width, then add spaces so it is exactly that wide."""
    return text[:width].ljust(width)


def make_line(record):
    """Build one fixed-length line from a record (a dictionary)."""
    return (pad(record["id"], ID_WIDTH)
            + pad(record["name"], NAME_WIDTH)
            + pad(record["type"], TYPE_WIDTH)
            + pad(record["level"], LEVEL_WIDTH))


def split_line(line):
    """Reverse of make_line: slice a line back into a record dictionary."""
    return {
        "id": line[0:6].strip(),
        "name": line[6:26].strip(),
        "type": line[26:36].strip(),
        "level": line[36:39].strip(),
    }


# ---------- File operations ----------

def load_records():
    """Read every record from the data file. Creates an empty file if none exists."""
    records = []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            for line in file:
                line = line.rstrip("\n")
                if line.strip() == "":
                    continue  # skip blank lines
                records.append(split_line(line))
    except FileNotFoundError:
        with open(DATA_FILE, "w", encoding="utf-8"):
            pass  # create an empty file
        print("No data file found, so a new empty one was created.")
    except OSError as error:
        print(f"Could not read the data file: {error}")
    return records


def save_records(records):
    """Write all records back to the file, one fixed-length line per record."""
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            for record in records:
                file.write(make_line(record) + "\n")
        return True
    except OSError as error:
        print(f"Could not save the data file: {error}")
        return False


# ---------- Validation ----------

def validate_record(record):
    """Check the fields of a record. Return an error message, or None if all is well."""
    if record["name"] == "":
        return "Name cannot be blank."
    if not record["name"].isascii():
        return "Name can only use plain English letters, numbers and spaces."
    if len(record["name"]) > NAME_WIDTH:
        return f"Name must be {NAME_WIDTH} characters or fewer."

    if record["type"] == "":
        return "Type cannot be blank."
    if not record["type"].isascii():
        return "Type can only use plain English letters, numbers and spaces."
    if len(record["type"]) > TYPE_WIDTH:
        return f"Type must be {TYPE_WIDTH} characters or fewer."

    if not record["level"].isdigit() or len(record["level"]) > LEVEL_WIDTH:
        return "Level must be a whole number from 1 to 100."
    if not 1 <= int(record["level"]) <= 100:
        return "Level must be a whole number from 1 to 100."

    return None


def find_record_by_id(records, record_id):
    """Return the record with this ID, or None if it does not exist."""
    for record in records:
        if record["id"] == record_id:
            return record
    return None


def ask(prompt):
    """Ask the user for text and remove extra spaces around it."""
    return input(prompt).strip()


# ---------- The five CRUD operations ----------

def add_record(records):
    """Create: ask for a new Pokemon, check it, and add it to the box."""
    print("\n--- Add a Pokemon ---")
    record = {
        "id": ask("ID (6 digits, e.g. 000025): "),
        "name": ask("Name (max 20 characters): "),
        "type": ask("Type (max 10 characters, e.g. Electric): "),
        "level": ask("Level (1-100): "),
    }

    if len(record["id"]) != ID_WIDTH or not record["id"].isascii() or not record["id"].isdigit():
        print("Error: ID must be exactly 6 digits.")
        return
    error = validate_record(record)
    if error:
        print("Error:", error)
        return
    if find_record_by_id(records, record["id"]) is not None:
        print("Error: a Pokemon with that ID already exists.")
        return

    record["level"] = record["level"].zfill(LEVEL_WIDTH)  # "20" -> "020"
    records.append(record)
    if save_records(records):
        print("Pokemon added to the PC box.")


def display_records(records):
    """Read: show every record in a neat table."""
    if not records:
        print("The PC box is empty.")
        return

    print()
    print(f"{'ID':<8}{'Name':<21}{'Type':<11}{'Level':>5}")
    print("-" * 45)
    for record in records:
        print(f"{record['id']:<8}{record['name']:<21}{record['type']:<11}{record['level']:>5}")
    print(f"\n{len(records)} Pokemon in the box.")


def search_by_id(records):
    """Search: find one Pokemon by its ID."""
    print("\n--- Search by ID ---")
    record_id = ask("Enter ID to search: ")
    record = find_record_by_id(records, record_id)
    if record is None:
        print("No Pokemon with that ID.")
    else:
        display_records([record])


def update_record(records):
    """Update: change a Pokemon's details. Press Enter to keep a value."""
    print("\n--- Update a Pokemon ---")
    record_id = ask("Enter ID to update: ")
    record = find_record_by_id(records, record_id)
    if record is None:
        print("No Pokemon with that ID.")
        return

    display_records([record])
    print("Press Enter to keep the current value.")
    updated = {
        "id": record["id"],  # the ID never changes
        "name": ask(f"Name [{record['name']}]: ") or record["name"],
        "type": ask(f"Type [{record['type']}]: ") or record["type"],
        "level": ask(f"Level [{record['level']}]: ") or record["level"],
    }

    error = validate_record(updated)
    if error:
        print("Error:", error)
        return

    updated["level"] = updated["level"].zfill(LEVEL_WIDTH)  # "20" -> "020"
    record.update(updated)  # change the record in the list
    if save_records(records):
        print("Pokemon updated.")


def delete_record(records):
    """Delete: remove a Pokemon from the box after confirming."""
    print("\n--- Delete a Pokemon ---")
    record_id = ask("Enter ID to delete: ")
    record = find_record_by_id(records, record_id)
    if record is None:
        print("No Pokemon with that ID.")
        return

    display_records([record])
    confirm = ask("Are you sure you want to delete this Pokemon? (y/n): ").lower()
    if confirm != "y":
        print("Delete cancelled.")
        return

    records.remove(record)
    if save_records(records):
        print("Pokemon deleted.")


# ---------- Menu and main program ----------

def show_menu():
    """Print the menu options."""
    print("\n=== PC BOX MENU ===")
    print("1. Add Pokemon")
    print("2. View All Pokemon")
    print("3. Search Pokemon by ID")
    print("4. Update Pokemon")
    print("5. Delete Pokemon")
    print("6. Exit")


def main():
    """Load the box, then keep showing the menu until the user exits."""
    records = load_records()
    print(f"Welcome to the PC Box! {len(records)} Pokemon loaded.")

    while True:
        show_menu()
        try:
            choice = int(input("Enter menu option: "))
        except ValueError:
            print("Invalid menu option. Please type a number from 1 to 6.")
            continue

        if choice == 1:
            add_record(records)
        elif choice == 2:
            display_records(records)
        elif choice == 3:
            search_by_id(records)
        elif choice == 4:
            update_record(records)
        elif choice == 5:
            delete_record(records)
        elif choice == 6:
            print("Goodbye! Your PC box has been saved.")
            break
        else:
            print("Please choose an option from 1 to 6.")


if __name__ == "__main__":
    main()
