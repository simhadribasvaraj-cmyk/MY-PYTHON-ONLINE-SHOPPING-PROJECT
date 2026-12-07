def read_choice(prompt, valid_choices):
    try:
        choice = input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print("\nInput cancelled.")
        return None
    if choice not in valid_choices:
        print("Invalid choice. Please select a listed option.")
        return None
    return choice


def pause():
    input("\nPress Enter to continue...")
