# End-to-End Automated ML Pipeline using Kubeflow & Kubernetes

An automated, scalable machine learning pipeline orchestrated with Kubeflow Pipelines (KFP) v2 on Kubernetes. This project demonstrates a complete end-to-end ML lifecycle including data preprocessing, model training (Logistic Regression), and performance evaluation with automated metrics logging.

## Pipeline Overview

This pipeline consists of three sequential steps:

1. **Data Preprocessing** - Loads and cleans CSV data with age, marks, and passed columns
2. **Model Training** - Trains a Logistic Regression model using scikit-learn
3. **Evaluation** - Computes accuracy metrics and displays them in the Kubeflow UI

## Files

- `pipeline.py` - KFP v2 pipeline definition (Python DSL)
- `pipeline.yaml` - Compiled pipeline (auto-generated)
- `data.csv` - Sample dataset with student age, marks, and pass/fail status
- `deploy.py` - Script to upload and run the pipeline
- `run.py` - Script to run an existing pipeline with new version

## How to Deploy

### Prerequisites

- Kubeflow Pipelines installed and accessible
- kubectl configured to access your Kubernetes cluster
- Network connectivity for pulling Python 3.9 container images

### Deployment Steps

1. **Access Kubeflow Pipelines UI**
   - Port-forward the Kubeflow UI service:
     ```bash
     kubectl port-forward -n kubeflow svc/ml-pipeline-ui 8080:80
     ```
   - Open your browser and navigate to `http://localhost:8080`

2. **Compile Pipeline (if you modified pipeline.py)**
   ```bash
   python pipeline.py
   ```

3. **Deploy Pipeline (Option A - Using Python Script)**
   ```bash
   python deploy.py
   ```
   This will automatically upload the pipeline and start a run.

   **OR Deploy Manually (Option B - Using UI)**
   - Click "Upload Pipeline" button in Kubeflow UI
   - Choose the `pipeline.yaml` file
   - Click "Create"

4. **Create Additional Runs**
   ```bash
   python run.py
   ```
   Or manually in the UI:
   - Navigate to the uploaded pipeline
   - Click "Create Run"
   - Provide a run name (optional)
   - Click "Start"

4. **Monitor Execution**
   - Watch the pipeline execute through all three steps
   - Each step will show as completed when finished
   - Check logs for each component if needed

5. **View Metrics**
   - After completion, metrics will automatically appear in the Kubeflow Pipelines Dashboard
   - The accuracy metric will be displayed as a percentage

## Pipeline Components

### Preprocess Component
- **Image**: python:3.9
- **Input**: None
- **Output**: Cleaned CSV data at `/tmp/clean.csv`
- **Function**: Creates sample dataset with age, marks, and passed columns

### Train Component
- **Image**: python:3.9
- **Input**: Cleaned CSV data
- **Output**: Trained model at `/tmp/model.joblib`
- **Function**: Trains Logistic Regression model on age and marks to predict passed status

### Evaluate Component
- **Image**: python:3.9
- **Input**: Trained model and cleaned data
- **Output**: Metrics JSON at `/tmp/mlpipeline-metrics.json`
- **Function**: Computes accuracy score and formats for Kubeflow UI

## Expected Results

- All three components should execute successfully
- Accuracy metric will be displayed in the Kubeflow UI
- Pipeline typically completes in under 5 minutes
- Accuracy should be 100% on this simple dataset

## Troubleshooting

- **Pipeline fails to upload**: Verify YAML syntax is correct
- **Component fails**: Check component logs in Kubeflow UI for error messages
- **Metrics not showing**: Ensure `/tmp/mlpipeline-metrics.json` is created with correct format
- **Network errors**: Verify connectivity for pulling container images and pip packages

## Future Enhancements

- Add model serving with KFServing for inference endpoints
- Implement cross-validation for better model evaluation
- Add hyperparameter tuning step
- Support loading external CSV files instead of hardcoded data
