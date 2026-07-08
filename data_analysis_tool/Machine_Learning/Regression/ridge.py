from sklearn.linear_model import Ridge
from .abstractregmodel import AbstractRegressionModel


class RidgeModel(AbstractRegressionModel):
    def buildModel(self, **kwargs):
        return Ridge(**kwargs)