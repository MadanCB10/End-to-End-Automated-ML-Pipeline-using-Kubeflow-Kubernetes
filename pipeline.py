"""
Kubeflow Pipelines v2 DSL Pipeline Definition
"""
from kfp import dsl
from kfp import compiler


@dsl.component(base_image="python:3.9", packages_to_install=["pandas"])
def preprocess_data(dataset: dsl.Output[dsl.Dataset]):
    """Preprocess the student data"""
    import pandas as pd

    df = pd.DataFrame(
        {
            "age": [18, 19, 20, 21, 22, 23],
            "marks": [35, 45, 52, 65, 70, 80],
            "passed": [0, 0, 1, 1, 1, 1],
        }
    )

    # Save to output artifact
    df.to_csv(dataset.path, index=False)

    print("✅ Preprocessing complete!")
    print(f"Data saved to {dataset.path}")


@dsl.component(
    base_image="python:3.9", packages_to_install=["pandas", "scikit-learn", "joblib"]
)
def train_model(dataset: dsl.Input[dsl.Dataset], model: dsl.Output[dsl.Model]):
    """Train Logistic Regression model"""
    import pandas as pd
    import joblib
    from sklearn.linear_model import LogisticRegression

    # Read data
    df = pd.read_csv(dataset.path)
    X = df[["age", "marks"]]
    y = df["passed"]

    # Train model
    lr_model = LogisticRegression()
    lr_model.fit(X, y)

    # Save model to output artifact
    joblib.dump(lr_model, model.path)

    print("✅ Training complete!")
    print(f"Model saved to {model.path}")


@dsl.component(
    base_image="python:3.9", packages_to_install=["pandas", "scikit-learn", "joblib"]
)
def evaluate_model(
    model: dsl.Input[dsl.Model],
    dataset: dsl.Input[dsl.Dataset],
    metrics: dsl.Output[dsl.Metrics],
):
    """Evaluate model and return accuracy"""
    import pandas as pd
    import joblib
    from sklearn.metrics import accuracy_score

    # Load model and data
    trained_model = joblib.load(model.path)
    df = pd.read_csv(dataset.path)
    X = df[["age", "marks"]]
    y = df["passed"]

    # Make predictions
    preds = trained_model.predict(X)
    acc = float(accuracy_score(y, preds))

    # Log metrics
    metrics.log_metric("accuracy", acc)
    metrics.log_metric("accuracy_percentage", acc * 100)

    print(f"✅ Evaluation complete! Accuracy: {acc*100:.2f}%")


@dsl.pipeline(
    name="Student Pass Prediction Pipeline",
    description="3-step ML pipeline: preprocess, train, evaluate",
)
def ml_pipeline():
    """Main pipeline definition"""

    # Step 1: Preprocess
    preprocess_task = preprocess_data()

    # Step 2: Train
    train_task = train_model(dataset=preprocess_task.outputs["dataset"])

    # Step 3: Evaluate
    evaluate_task = evaluate_model(
        model=train_task.outputs["model"], dataset=preprocess_task.outputs["dataset"]
    )


if __name__ == "__main__":
    # Compile the pipeline
    compiler.Compiler().compile(pipeline_func=ml_pipeline, package_path="pipeline.yaml")
    print("✅ Pipeline compiled successfully to pipeline.yaml")
