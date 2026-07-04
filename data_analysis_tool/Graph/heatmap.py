import matplotlib.pyplot as plt
import pandas as pd

from .abstractgraph import AbstractGraph


class HeatMap(AbstractGraph):
    def plot(self, df: pd.DataFrame) -> plt.Figure:
        corr = df.select_dtypes(include="number").corr()
        fig, ax = plt.subplots()
        im = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
        ax.set_xticks(range(len(corr.columns)), labels=corr.columns, rotation=45, ha="right")
        ax.set_yticks(range(len(corr.columns)), labels=corr.columns)
        fig.colorbar(im, ax=ax)
        return fig