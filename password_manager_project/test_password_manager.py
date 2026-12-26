import json
import os
import stat

import pytest

import main
from crypto import WrongPasswordError
from vault import Vault


@pytest.fixture
def path(tmp_path):
    return str(tmp_path / "vault.json")


def test_entries_survive_reopening(path):
    vault = Vault.create("correct horse", path)
    vault.add_password("github", "alice", "s3cret-value")
    vault.add_password("bank", "alice", "other")

    reopened = Vault.open("correct horse", path)
    assert reopened.get_password("github") == {"username": "alice", "password": "s3cret-value"}
    assert reopened.list_services() == ["bank", "github"]
    assert reopened.get_password("missing") is None


def test_wrong_password_is_rejected(path):
    Vault.create("correct horse", path)
    with pytest.raises(WrongPasswordError):
        Vault.open("wrong", path)


def test_changed_vault_is_rejected(path):
    Vault.create("pw", path).add_password("github", "alice", "x")
    with open(path) as f:
        data = json.load(f)
    data["ciphertext"] = ("00" if data["ciphertext"][:2] != "00" else "01") + data["ciphertext"][2:]
    with open(path, "w") as f:
        json.dump(data, f)
    with pytest.raises(WrongPasswordError):
        Vault.open("pw", path)


def test_file_holds_no_plaintext_and_no_key(path):
    vault = Vault.create("master-pw", path)
    vault.add_password("github", "alice", "s3cret-value")
    with open(path) as f:
        text = f.read()
    for secret in ("github", "alice", "s3cret-value", "master-pw", vault._key.hex()):
        assert secret not in text
    assert set(json.loads(text)) == {"salt", "nonce", "ciphertext"}


def test_nonce_changes_on_every_save(path):
    vault = Vault.create("pw", path)
    nonces = set()
    for i in range(5):
        vault.add_password(f"s{i}", "u", "p")
        with open(path) as f:
            nonces.add(json.load(f)["nonce"])
    assert len(nonces) == 5


def test_create_does_not_overwrite_a_vault(path):
    Vault.create("pw", path)
    with pytest.raises(FileExistsError):
        Vault.create("other", path)


@pytest.mark.skipif(os.name == "nt", reason="POSIX permissions")
def test_vault_is_readable_by_owner_only(path):
    Vault.create("pw", path)
    assert stat.S_IMODE(os.stat(path).st_mode) == 0o600


def test_command_line_first_run_then_unlock(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    def run(secrets, answers):
        secrets, answers = iter(secrets), iter(answers)
        monkeypatch.setattr(main, "getpass", lambda prompt: next(secrets))
        monkeypatch.setattr("builtins.input", lambda prompt: next(answers))
        main.main()
        return capsys.readouterr().out

    assert "Password added." in run(["pw", "pw", "hunter2"], ["1", "github", "alice", "4"])
    assert "Username: alice, Password: hunter2" in run(["pw"], ["2", "github", "4"])
    assert "Wrong master password" in run(["nope"], [])
