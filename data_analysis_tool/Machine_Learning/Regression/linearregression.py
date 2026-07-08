from sklearn.linear_model import LinearRegression
from .abstractregmodel import AbstractRegressionModel


class LinearRegressionModel(AbstractRegressionModel):
    def buildModel(self, **kwargs):
        return LinearRegression(**kwargs)