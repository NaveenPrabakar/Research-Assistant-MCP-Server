import matplotlib.pyplot as plt
import pandas as pd

from .abstractgraph import AbstractGraph


class PieChart(AbstractGraph):
    def plot(self, df: pd.DataFrame, values: str, labels: str) -> plt.Figure:
        fig, ax = plt.subplots()
        ax.pie(df[values], labels=df[labels], autopct="%1.1f%%")
        return fig