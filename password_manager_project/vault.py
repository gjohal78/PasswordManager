"""The encrypted vault file."""
import json
import os

from crypto import SALT_BYTES, decrypt, derive_key, encrypt

VAULT_FILE = "vault.json"


class Vault:
    """Credentials in memory, saved to disk only in encrypted form."""

    def __init__(self, path, key, salt, entries):
        self._path = path
        self._key = key
        self._salt = salt
        self._entries = entries

    @classmethod
    def create(cls, master_password, path=VAULT_FILE):
        if os.path.exists(path):
            raise FileExistsError(path)
        salt = os.urandom(SALT_BYTES)
        vault = cls(path, derive_key(master_password, salt), salt, {})
        vault._save()
        return vault

    @classmethod
    def open(cls, master_password, path=VAULT_FILE):
        """Raises WrongPasswordError if the password is wrong or the file was changed."""
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        salt = bytes.fromhex(data["salt"])
        key = derive_key(master_password, salt)
        plaintext = decrypt(key, bytes.fromhex(data["nonce"]), bytes.fromhex(data["ciphertext"]))
        return cls(path, key, salt, json.loads(plaintext))

    def _save(self):
        nonce, ciphertext = encrypt(self._key, json.dumps(self._entries).encode("utf-8"))
        data = {"salt": self._salt.hex(), "nonce": nonce.hex(), "ciphertext": ciphertext.hex()}
        # Write a new file and swap it in, so a crash cannot leave a half-written vault.
        tmp = f"{self._path}.tmp"
        with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
            json.dump(data, f)
        os.replace(tmp, self._path)

    def add_password(self, service, username, password):
        self._entries[service] = {"username": username, "password": password}
        self._save()

    def get_password(self, service):
        return self._entries.get(service)

    def list_services(self):
        return sorted(self._entries)
