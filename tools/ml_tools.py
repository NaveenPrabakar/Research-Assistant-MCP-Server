from data_analysis_tool.Machine_Learning.Classification.logisticregression import LogisticRegressionModel
from data_analysis_tool.Machine_Learning.Classification.decisiontree import DecisionTreeModel
from data_analysis_tool.Machine_Learning.Regression.linearregression import LinearRegressionModel
from data_analysis_tool.Machine_Learning.Regression.ridge import RidgeModel

from mcp_instance import mcp
from state import dataframes, models

MODEL_REGISTRY = {
    "logistic": LogisticRegressionModel,
    "tree": DecisionTreeModel,
    "linear": LinearRegressionModel,
    "ridge": RidgeModel,
}


@mcp.tool()
def trainModel(modelId: str, dataId: str, modelType: str, target: str, features: list[str] = None) -> str:
    """Fit a model on dataId. modelType is one of: logistic, tree, linear, ridge. features defaults to all columns except target."""
    df = dataframes[dataId]
    X = df[features] if features else df.drop(columns=[target])
    y = df[target]
    model = MODEL_REGISTRY[modelType]()
    model.fit(X, y)
    models[modelId] = model
    return f"Trained {modelType} model '{modelId}' on {len(df)} rows."


@mcp.tool()
def predictModel(modelId: str, dataId: str, features: list[str] = None) -> str:
    """Predict using a trained model. features defaults to all columns in dataId (drop the target column first if it's still present)."""
    df = dataframes[dataId]
    X = df[features] if features else df
    return str(list(models[modelId].predict(X)))


@mcp.tool()
def scoreModel(modelId: str, dataId: str, target: str, features: list[str] = None) -> str:
    """Score a trained model — accuracy for classifiers, R^2 for regressors."""
    df = dataframes[dataId]
    X = df[features] if features else df.drop(columns=[target])
    y = df[target]
    return f"Score: {models[modelId].score(X, y)}"