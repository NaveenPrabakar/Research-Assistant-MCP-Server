from sklearn.linear_model import LogisticRegression
from .abstractclassmodel import AbstractClassificationModel


class LogisticRegressionModel(AbstractClassificationModel):
    def buildModel(self, **kwargs):
        return LogisticRegression(**kwargs)