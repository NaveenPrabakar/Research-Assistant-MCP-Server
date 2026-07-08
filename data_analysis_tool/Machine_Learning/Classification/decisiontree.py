from sklearn.tree import DecisionTreeClassifier
from .abstractclassmodel import AbstractClassificationModel


class DecisionTreeModel(AbstractClassificationModel):
    def buildModel(self, **kwargs):
        return DecisionTreeClassifier(**kwargs)