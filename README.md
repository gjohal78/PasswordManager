# Secure Password Manager

![tests](https://github.com/gjohal78/PasswordManager/actions/workflows/tests.yml/badge.svg)

A command-line password manager in Python. Credentials are kept in one encrypted file that only the master password can open.

## How it protects the vault

| Part | What it does |
|---|---|
| Key | Derived from the master password with **scrypt** (N=2^17, r=8, p=1) and a random salt. The key is never written to disk |
| Encryption | **AES-256-GCM** with a new random nonce on every save |
| Unlocking | There is no stored password hash. GCM authentication fails if the password is wrong or the file was changed |
| File | Written with owner-only permissions (Linux and macOS) and swapped in atomically, so a crash cannot leave half a vault |

## Getting started

```bash
git clone https://github.com/gjohal78/PasswordManager.git
cd PasswordManager/password_manager_project
pip install -r requirements.txt
python main.py
```

The first run asks for a new master password. There is no way to recover a forgotten one.

## Tests

```bash
pip install pytest
pytest -q
```

The tests cover reopening a vault, a wrong password, a modified file, nonce reuse, file permissions and the command line itself.

## What it does not protect against

- Malware on the same computer, which can read the master password as you type it.
- Someone looking at the screen: option 2 prints the password.

This is a learning project and has not been audited. Use an established password manager for real accounts.
