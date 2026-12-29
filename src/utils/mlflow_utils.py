"""MLflow setup shared by the apps in src/.

Apps call setup_mlflow("<experiment>") once, mark functions with @trace, and the
evals call log_experiment(). See docs/MLFLOW_CONCEPTS.md.
"""

import httpx
import mlflow
from mlflow.langchain import autolog

# Use 127.0.0.1, not localhost: on macOS, AirPlay answers on localhost:5000.
TRACKING_URI = "http://127.0.0.1:5000"

# @trace records a function's inputs, output, duration and errors as one span.
trace = mlflow.trace

# Off until an app calls setup_mlflow, so scripts that only import utils.llm record nothing.
mlflow.tracing.disable()


def setup_mlflow(experiment: str) -> None:
    """Trace this app into `experiment`, or carry on without tracing if MLflow is down."""
    try:
        httpx.get(f"{TRACKING_URI}/health", timeout=2).raise_for_status()
    except httpx.HTTPError:
        print(f"MLflow is not running at {TRACKING_URI}: tracing is off.")
        return
    # Where to send data, and which experiment to file it under.
    mlflow.set_tracking_uri(TRACKING_URI)
    mlflow.set_experiment(experiment)
    mlflow.tracing.enable()
    autolog()  # Also trace LangChain calls.


def log_experiment(run_name: str, params: dict, metrics: dict) -> None:
    """Record one run's settings and scores, if setup_mlflow reached the server."""
    if mlflow.get_tracking_uri() != TRACKING_URI:
        return
    # One run = one row in the dashboard: parameters are settings, metrics are scores.
    with mlflow.start_run(run_name=run_name):
        mlflow.log_params(params)
        mlflow.log_metrics(metrics)
