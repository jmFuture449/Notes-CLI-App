import datetime
import sys

import notes_cli


def test_add_note_persists_note_with_utc_timestamp(tmp_path, monkeypatch):
    data_file = tmp_path / "notes.json"
    monkeypatch.setattr(notes_cli, "DATA_FILE", str(data_file))

    notes_cli.add_note("Finish report", "work")

    saved_notes = notes_cli.load_notes()
    assert len(saved_notes) == 1
    assert saved_notes[0]["text"] == "Finish report"
    assert saved_notes[0]["label"] == "work"
    timestamp = datetime.datetime.fromisoformat(saved_notes[0]["created"])
    assert timestamp.tzinfo == datetime.timezone.utc


def test_cli_lists_only_notes_with_requested_label(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.setattr(
        notes_cli, "DATA_FILE", str(tmp_path / "notes.json")
    )

    notes = (("Finish report", "work"), ("Buy groceries", "personal"))
    for text, label in notes:
        monkeypatch.setattr(sys, "argv", ["notes_cli.py", "add", text, label])
        notes_cli.main()

    monkeypatch.setattr(
        sys, "argv", ["notes_cli.py", "list", "--label", "work"]
    )
    notes_cli.main()

    output = capsys.readouterr().out.splitlines()
    assert len(output) == 1
    assert "[work] Finish report" in output[0]
