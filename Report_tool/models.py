from dataclasses import dataclass, field


@dataclass(slots=True)
class Note:
    section: str
    content: str


@dataclass(slots=True)
class Report:
    title: str
    notes: list[Note] = field(default_factory=list)