from abc import ABC, abstractmethod


class AbstractClassificationModel(ABC):
    """Template for classifiers. Subclasses provide the sklearn estimator; fit/predict/score are shared."""

    def __init__(self, **kwargs):
        self.model = self._build_model(**kwargs)

    @abstractmethod
    def _build_model(self, **kwargs):
        """Return the underlying sklearn estimator."""

    def fit(self, X, y):
        self.model.fit(X, y)
        return self

    def predict(self, X):
        return self.model.predict(X)

    def score(self, X, y):
        return self.model.score(X, y)