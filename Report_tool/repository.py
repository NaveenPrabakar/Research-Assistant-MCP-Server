from collections import defaultdict

from .models import Note


class NoteRepository:
    """
    Only responsible for storing notes.
    """

    def __init__(self):
        self._notes: list[Note] = []

    def add(self, note: Note):
        self._notes.append(note)

    def clear(self):
        self._notes.clear()

    def all(self) -> list[Note]:
        return list(self._notes)

    def grouped(self) -> dict[str, list[Note]]:
        groups = defaultdict(list)

        for note in self._notes:
            groups[note.section].append(note)

        return dict(groups)