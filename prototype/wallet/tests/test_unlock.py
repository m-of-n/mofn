"""`engine/unlock.py`: how a passphrase reaches the engine (#65-c2 A3).

Three sources: handed over in-process (`mofn run`, the desktop app), the
first line of stdin (`--passphrase-stdin`), or a terminal prompt. In each, an
empty passphrase is refused, and only the first stdin line is read, with its
line ending removed and nothing else. The prompt paths are not reached by the
CLI tests, which always use stdin, so they are tested here with `getpass`
replaced.
"""

import io

import pytest

from engine import unlock
from engine.errors import WalletError


def test_given_is_returned_as_bytes():
    given = bytearray(b"correct horse")
    out = unlock.passphrase(False, given=given)
    assert out == b"correct horse" and type(out) is bytes


def test_given_empty_is_refused():
    with pytest.raises(WalletError, match="empty"):
        unlock.passphrase(True, given=b"")


@pytest.mark.parametrize(
    "stdin, expected",
    [
        ("pw\n", b"pw"),
        ("pw\r\n", b"pw"),  # Windows line ending
        ("pw", b"pw"),  # no newline at end of input
        ("pw\nsecond line\n", b"pw"),  # only the first line is read
        (" pw \n", b" pw "),  # spaces are part of the passphrase
        ("päss\n", "päss".encode("utf-8")),
    ],
)
def test_stdin_first_line(monkeypatch, stdin, expected):
    monkeypatch.setattr("sys.stdin", io.StringIO(stdin))
    assert unlock.passphrase(True) == expected


@pytest.mark.parametrize("stdin", ["", "\n", "\r\n"])
def test_stdin_empty_is_refused(monkeypatch, stdin):
    monkeypatch.setattr("sys.stdin", io.StringIO(stdin))
    with pytest.raises(WalletError, match="empty"):
        unlock.passphrase(True)


def prompts(monkeypatch, *answers):
    asked = []
    it = iter(answers)

    def fake(prompt):
        asked.append(prompt)
        return next(it)

    monkeypatch.setattr(unlock.getpass, "getpass", fake)
    return asked


def test_prompt_once(monkeypatch):
    asked = prompts(monkeypatch, "pw")
    assert unlock.passphrase(False) == b"pw"
    assert asked == ["passphrase: "]


def test_prompt_confirm_matching(monkeypatch):
    asked = prompts(monkeypatch, "pw", "pw")
    assert unlock.passphrase(False, confirm=True) == b"pw"
    assert asked == ["passphrase: ", "passphrase again: "]


def test_prompt_confirm_differs(monkeypatch):
    prompts(monkeypatch, "pw", "wp")
    with pytest.raises(WalletError, match="differ"):
        unlock.passphrase(False, confirm=True)


def test_prompt_empty_is_refused(monkeypatch):
    prompts(monkeypatch, "")
    with pytest.raises(WalletError, match="empty"):
        unlock.passphrase(False)


def test_stdin_never_prompts(monkeypatch):
    asked = prompts(monkeypatch)
    monkeypatch.setattr("sys.stdin", io.StringIO("pw\n"))
    unlock.passphrase(True, confirm=True)
    assert asked == []
