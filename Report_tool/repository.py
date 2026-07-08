from collections import defaultdict

from .models import Note


class NoteRepository:
    """
    Only responsible for storing notes.
    """

    def __init__(self):
        self.notes: list[Note] = []

    def add(self, note: Note):
        self.notes.append(note)

    def clear(self):
        self.notes.clear()

    def all(self) -> list[Note]:
        return list(self.notes)

    def grouped(self) -> dict[str, list[Note]]:
        groups = defaultdict(list)

        for note in self.notes:
            groups[note.section].append(note)

        return dict(groups)