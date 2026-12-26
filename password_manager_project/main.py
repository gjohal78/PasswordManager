import os
from getpass import getpass

from crypto import WrongPasswordError
from vault import VAULT_FILE, Vault


def unlock():
    """Open the vault, or create one on first use. Returns None if that fails."""
    if not os.path.exists(VAULT_FILE):
        print("Setting up for first use...")
        master_password = getpass("Create a master password: ")
        if not master_password:
            print("The master password cannot be empty.")
            return None
        if master_password != getpass("Repeat the master password: "):
            print("The passwords do not match.")
            return None
        vault = Vault.create(master_password)
        print("Setup complete.")
        return vault

    try:
        return Vault.open(getpass("Enter master password: "))
    except WrongPasswordError:
        print("Wrong master password, or the vault file was changed.")
        return None


def main():
    vault = unlock()
    if vault is None:
        return

    while True:
        print("\nOptions: [1] Add Password [2] Get Password [3] List Services [4] Exit")
        choice = input("Choose an option: ")

        if choice == '1':
            service = input("Enter service name: ")
            username = input("Enter username: ")
            password = getpass("Enter password: ")
            vault.add_password(service, username, password)
            print("Password added.")
        elif choice == '2':
            service = input("Enter service name: ")
            entry = vault.get_password(service)
            if entry:
                print(f"Username: {entry['username']}, Password: {entry['password']}")
            else:
                print("Service not found.")
        elif choice == '3':
            print("Saved services:")
            for service in vault.list_services():
                print(f" - {service}")
        elif choice == '4':
            print("Goodbye!")
            break
        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()
