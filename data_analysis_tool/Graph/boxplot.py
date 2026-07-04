import matplotlib.pyplot as plt
import pandas as pd

from .abstractgraph import AbstractGraph


class BoxPlot(AbstractGraph):
    def plot(self, df: pd.DataFrame, columns: list[str]) -> plt.Figure:
        fig, ax = plt.subplots()
        ax.boxplot([df[col].dropna() for col in columns], tick_labels=columns)
        return fig