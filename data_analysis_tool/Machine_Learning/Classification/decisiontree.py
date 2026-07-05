from sklearn.tree import DecisionTreeClassifier
from .abstractclassmodel import AbstractClassificationModel


class DecisionTreeModel(AbstractClassificationModel):
    def _build_model(self, **kwargs):
        return DecisionTreeClassifier(**kwargs)