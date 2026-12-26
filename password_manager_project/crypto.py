"""Key derivation and authenticated encryption for the vault."""
import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

SALT_BYTES = 16
NONCE_BYTES = 12
KEY_BYTES = 32  # AES-256

# OWASP's recommended scrypt cost (about 128 MB of memory per guess).
SCRYPT_N = 2**17
SCRYPT_R = 8
SCRYPT_P = 1


class WrongPasswordError(Exception):
    """The master password is wrong, or the vault file was modified."""


def derive_key(master_password, salt):
    kdf = Scrypt(salt=salt, length=KEY_BYTES, n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P)
    return kdf.derive(master_password.encode("utf-8"))


def encrypt(key, plaintext):
    # A nonce must never repeat under the same key, so make a new one every time.
    nonce = os.urandom(NONCE_BYTES)
    return nonce, AESGCM(key).encrypt(nonce, plaintext, None)


def decrypt(key, nonce, ciphertext):
    try:
        return AESGCM(key).decrypt(nonce, ciphertext, None)
    except InvalidTag:
        raise WrongPasswordError from None
