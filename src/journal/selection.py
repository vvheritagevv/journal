def select_entry(entries):
    if not entries:
        return None

    choice = input("\nSelect entry: ")

    try:
        index = int(choice) - 1
    except ValueError:
        print("Please enter a number.")
        return None

    if index < 0 or index >= len(entries):
        print("Invalid selection.")
        return None

    return entries[index]
