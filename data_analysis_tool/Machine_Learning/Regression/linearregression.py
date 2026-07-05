from sklearn.linear_model import LinearRegression
from .abstractregmodel import AbstractRegressionModel


class LinearRegressionModel(AbstractRegressionModel):
    def _build_model(self, **kwargs):
        return LinearRegression(**kwargs)