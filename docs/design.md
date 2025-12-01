# Design Document

## Overview

This design describes a 3-step Kubeflow ML Pipeline implemented using Argo Workflows. The pipeline orchestrates data preprocessing, model training, and evaluation steps using containerized Python components. Each step runs in isolation with artifacts passed through a shared volume.

## Architecture

The pipeline follows a Directed Acyclic Graph (DAG) pattern with three sequential steps:

```
Preprocess → Train → Evaluate
```

### Component Flow

1. **Preprocess**: Creates sample CSV data and outputs to shared volume
2. **Train**: Reads CSV, trains Logistic Regression model, saves model artifact
3. **Evaluate**: Loads model and data, computes accuracy, outputs Kubeflow metrics

### Technology Stack

- **Orchestration**: Argo Workflows (Kubeflow Pipelines backend)
- **Runtime**: Python 3.9 containers
- **ML Framework**: scikit-learn (LogisticRegression)
- **Serialization**: joblib for model persistence
- **Data Format**: CSV for datasets, JSON for metrics

## Components and Interfaces

### 1. Preprocessing Component

**Container Image**: `python:3.9`

**Inputs**: None

**Outputs**:
- Artifact: `cleaned_data` at `/tmp/clean.csv`

**Implementation**:
- Creates a pandas DataFrame with sample data (age, marks, passed columns)
- Writes DataFrame to CSV format
- Mounts shared volume at `/tmp`

**Data Schema**:
```
age: integer values [18,19,20,21,22,23]
marks: integer values [35,45,52,65,70,80]
passed: binary target [0,0,1,1,1,1]
```

### 2. Training Component

**Container Image**: `python:3.9`

**Inputs**:
- Artifact: `cleaned_data` from preprocessing step

**Outputs**:
- Artifact: `model` at `/tmp/model.joblib`

**Implementation**:
- Reads CSV from `/tmp/clean.csv`
- Extracts features (age, marks) and target (passed)
- Trains LogisticRegression model using scikit-learn
- Serializes model using joblib
- Mounts shared volume at `/tmp`

**Dependencies**:
- Depends on `preprocess` task completion

### 3. Evaluation Component

**Container Image**: `python:3.9`

**Inputs**:
- Artifact: `model` from training step
- Artifact: `cleaned_data` (implicitly available on shared volume)

**Outputs**:
- Artifact: `mlpipeline-metrics` at `/tmp/mlpipeline-metrics.json`

**Implementation**:
- Loads trained model from `/tmp/model.joblib`
- Reads test data from `/tmp/clean.csv`
- Generates predictions using loaded model
- Computes accuracy score
- Writes metrics in Kubeflow-compatible JSON format
- Mounts shared volume at `/tmp`

**Metrics Format**:
```json
{
  "metrics": [{
    "name": "accuracy",
    "numberValue": <float>,
    "format": "PERCENTAGE"
  }]
}
```

**Dependencies**:
- Depends on `train` task completion

## Data Models

### CSV Data Structure

```python
{
    "age": [18, 19, 20, 21, 22, 23],
    "marks": [35, 45, 52, 65, 70, 80],
    "passed": [0, 0, 1, 1, 1, 1]
}
```

### Model Artifact

- Format: joblib serialized scikit-learn LogisticRegression object
- Location: `/tmp/model.joblib`
- Persistence: Stored on shared emptyDir volume during pipeline execution

### Metrics Artifact

- Format: JSON conforming to Kubeflow Pipelines metrics schema
- Location: `/tmp/mlpipeline-metrics.json`
- Schema:
  ```json
  {
    "metrics": [
      {
        "name": string,
        "numberValue": float,
        "format": "PERCENTAGE" | "RAW"
      }
    ]
  }
  ```

## Pipeline Configuration

### Argo Workflow Specification

**API Version**: `argoproj.io/v1alpha1`

**Kind**: `Workflow`

**Metadata**:
- `generateName`: `simple-ml-pipeline-` (auto-generates unique suffix)

**Spec**:
- `entrypoint`: `ml-pipeline` (main DAG template)
- `templates`: Array of component templates and DAG definition

### Volume Management

**Volume Type**: `emptyDir`

**Purpose**: Shared temporary storage for artifacts between pipeline steps

**Mount Path**: `/tmp` in all containers

**Lifecycle**: Volume exists only during pipeline execution, deleted after completion

### Dependency Management

Dependencies are declared in the DAG using the `dependencies` field:
- `train` depends on `[preprocess]`
- `evaluate` depends on `[train]`

This ensures sequential execution and artifact availability.

## Error Handling

### Component Failures

- If any component fails, the pipeline execution stops
- Argo Workflows will mark the workflow as failed
- Logs are available in Kubeflow UI for debugging

### Data Validation

- No explicit validation in this minimal implementation
- Assumes CSV data is well-formed
- Model training errors will cause container failure

### Missing Dependencies

- Python packages (pandas, scikit-learn, joblib) must be installed at runtime
- Installation happens via inline pip commands in container args
- Network connectivity required for package downloads

## Testing Strategy

### Unit Testing

Not applicable for this pipeline-as-code approach. Testing occurs at integration level.

### Integration Testing

1. **Pipeline Upload Test**: Verify YAML uploads successfully to Kubeflow UI
2. **Execution Test**: Run pipeline and verify all three steps complete
3. **Artifact Test**: Verify artifacts are created at expected paths
4. **Metrics Test**: Verify accuracy metric appears in Kubeflow Dashboard

### Manual Validation

1. Upload `pipeline.yaml` to Kubeflow Pipelines UI
2. Create a new run
3. Monitor execution of all three steps
4. Verify metrics display in the UI
5. Check logs for each component

### Expected Outcomes

- All three components execute successfully
- Accuracy metric displays as percentage in UI
- Pipeline completes in under 5 minutes
- No error messages in component logs

## Deployment

### Prerequisites

- Kubeflow Pipelines installed and accessible
- Access to Kubeflow Pipelines UI
- Network access for pulling Python 3.9 container image
- Network access for pip package installation

### Deployment Steps

1. Save the pipeline definition as `pipeline.yaml`
2. Open Kubeflow Pipelines UI
3. Click "Upload Pipeline"
4. Select `pipeline.yaml` file
5. Click "Create"
6. Navigate to created pipeline
7. Click "Create Run"
8. Monitor execution in the UI

### Configuration

No additional configuration required. All settings are embedded in the YAML.

## Future Enhancements

### Optional: Model Serving with KFServing

If model deployment is required:
- Create InferenceService resource
- Point to trained model artifact
- Expose REST endpoint for predictions
- Configure autoscaling and monitoring

This is not included in the current scope but can be added as a follow-up task.
