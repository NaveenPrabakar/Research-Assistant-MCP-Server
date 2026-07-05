from sklearn.linear_model import Ridge
from .abstractregmodel import AbstractRegressionModel


class RidgeModel(AbstractRegressionModel):
    def _build_model(self, **kwargs):
        return Ridge(**kwargs)