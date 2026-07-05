from sklearn.linear_model import LogisticRegression
from .abstractclassmodel import AbstractClassificationModel


class LogisticRegressionModel(AbstractClassificationModel):
    def _build_model(self, **kwargs):
        return LogisticRegression(**kwargs)