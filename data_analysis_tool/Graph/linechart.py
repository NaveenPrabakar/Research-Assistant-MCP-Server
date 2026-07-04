import matplotlib.pyplot as plt
import pandas as pd

from .abstractgraph import AbstractGraph


class LineChart(AbstractGraph):
    def plot(self, df: pd.DataFrame, x: str, y: str) -> plt.Figure:
        fig, ax = plt.subplots()
        ax.plot(df[x], df[y])
        ax.set_xlabel(x)
        ax.set_ylabel(y)
        return fig