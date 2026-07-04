from abc import ABC, abstractmethod

import matplotlib
matplotlib.use("Agg")  
import matplotlib.pyplot as plt
import pandas as pd


class AbstractGraph(ABC):
    """
    Base for chart types. Subclasses implement plot(); save() is shared so a
    new chart type only ever needs a plot() method.
    """

    @abstractmethod
    def plot(self, df: pd.DataFrame, **kwargs) -> plt.Figure:
        ...

    def save(self, df: pd.DataFrame, path: str, **kwargs) -> str:
        fig = self.plot(df, **kwargs)
        fig.savefig(path, bbox_inches="tight")
        plt.show()
        plt.close(fig)
        return path