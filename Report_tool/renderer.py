from abc import ABC, abstractmethod

from .models import Report


class ReportRenderer(ABC):

    @abstractmethod
    def render(self, report: Report):
        ...