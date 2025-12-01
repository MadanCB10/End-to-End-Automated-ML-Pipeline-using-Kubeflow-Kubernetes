# Requirements Document

## Introduction

This document specifies the requirements for a 3-step Kubeflow ML Pipeline that performs data preprocessing, model training, and evaluation. The pipeline will process CSV data, train a Logistic Regression model, and display metrics in the Kubeflow UI.

## Glossary

- **Pipeline**: The Kubeflow Pipelines workflow that orchestrates the three steps
- **Preprocessing Component**: The first step that loads and cleans CSV data
- **Training Component**: The second step that trains a Logistic Regression model
- **Evaluation Component**: The third step that computes accuracy metrics
- **Kubeflow UI**: The Kubeflow Pipelines Dashboard where metrics are visualized
- **Artifact**: Data or model files passed between pipeline steps

## Requirements

### Requirement 1

**User Story:** As a data scientist, I want to preprocess CSV data in the pipeline, so that clean data is available for model training

#### Acceptance Criteria

1. THE Preprocessing Component SHALL load CSV data with features age, marks and target passed
2. THE Preprocessing Component SHALL clean the data and remove any invalid entries
3. THE Preprocessing Component SHALL output the cleaned data as a CSV artifact at /tmp/clean.csv
4. THE Preprocessing Component SHALL use Python 3.9 as the runtime environment

### Requirement 2

**User Story:** As a data scientist, I want to train a Logistic Regression model, so that I can make predictions on the data

#### Acceptance Criteria

1. WHEN the Preprocessing Component completes, THE Training Component SHALL read the cleaned CSV data
2. THE Training Component SHALL extract features age and marks as input variables
3. THE Training Component SHALL extract column passed as the target variable
4. THE Training Component SHALL train a Logistic Regression model using scikit-learn
5. THE Training Component SHALL serialize the trained model to /tmp/model.joblib using joblib
6. THE Training Component SHALL use Python 3.9 as the runtime environment

### Requirement 3

**User Story:** As a data scientist, I want to evaluate model performance, so that I can assess the quality of predictions

#### Acceptance Criteria

1. WHEN the Training Component completes, THE Evaluation Component SHALL load the trained model
2. THE Evaluation Component SHALL load the cleaned CSV data for evaluation
3. THE Evaluation Component SHALL compute predictions using the trained model
4. THE Evaluation Component SHALL calculate accuracy score comparing predictions to actual values
5. THE Evaluation Component SHALL output metrics in JSON format to /tmp/mlpipeline-metrics.json
6. THE Evaluation Component SHALL format the accuracy metric as PERCENTAGE for Kubeflow UI display
7. THE Evaluation Component SHALL use Python 3.9 as the runtime environment

### Requirement 4

**User Story:** As a data scientist, I want the pipeline steps to execute in sequence, so that data flows correctly through preprocessing, training, and evaluation

#### Acceptance Criteria

1. THE Pipeline SHALL execute the Preprocessing Component first
2. WHEN the Preprocessing Component completes, THE Pipeline SHALL execute the Training Component
3. WHEN the Training Component completes, THE Pipeline SHALL execute the Evaluation Component
4. THE Pipeline SHALL pass the cleaned data artifact from Preprocessing to Training
5. THE Pipeline SHALL pass the model artifact from Training to Evaluation
6. THE Pipeline SHALL use a shared volume for artifact storage between components

### Requirement 5

**User Story:** As a data scientist, I want to deploy the pipeline to Kubeflow, so that I can run it in the Kubeflow environment

#### Acceptance Criteria

1. THE Pipeline SHALL be defined in YAML format compatible with Argo Workflows
2. THE Pipeline SHALL be uploadable to the Kubeflow Pipelines UI
3. THE Pipeline SHALL display metrics in the Kubeflow Pipelines Dashboard after execution
4. THE Pipeline SHALL use the apiVersion argoproj.io/v1alpha1
5. THE Pipeline SHALL generate a unique name with prefix "simple-ml-pipeline-"
