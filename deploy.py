"""
Deploy and run the Kubeflow ML Pipeline
"""
import kfp
import time

# Connect to Kubeflow
client = kfp.Client(host="http://localhost:8080")

try:
    # Upload the compiled pipeline
    pipeline = client.upload_pipeline(
        pipeline_package_path="pipeline.yaml",
        pipeline_name="student-pass-prediction-pipeline",
        description="KFP v2 pipeline for student pass prediction with metrics",
    )

    print(f"✅ Pipeline uploaded successfully!")
    print(f"Pipeline Name: student-pass-prediction-pipeline")

    # Create or get experiment
    experiment_name = "ml-pipeline-experiment"
    try:
        experiment = client.create_experiment(name=experiment_name)
        experiment_id = experiment.experiment_id
        print(f"✅ Experiment created: {experiment_name}")
    except:
        experiments = client.list_experiments(page_size=100)
        for exp in experiments.experiments:
            if exp.display_name == experiment_name:
                experiment_id = exp.experiment_id
                print(f"✅ Using existing experiment: {experiment_name}")
                break

    # Get pipeline details
    pipeline_id = (
        pipeline.pipeline_id if hasattr(pipeline, "pipeline_id") else pipeline.id
    )

    # Get latest version
    versions = client.list_pipeline_versions(pipeline_id=pipeline_id, page_size=1)
    version_id = versions.pipeline_versions[0].pipeline_version_id

    # Create a run
    run_name = f"student-prediction-run-{int(time.time())}"

    run = client.run_pipeline(
        experiment_id=experiment_id,
        job_name=run_name,
        pipeline_id=pipeline_id,
        version_id=version_id,
    )

    run_id = run.run_id if hasattr(run, "run_id") else run.id

    print(f"\n✅ Pipeline run started!")
    print(f"Run Name: {run_name}")
    print(f"Run ID: {run_id}")
    print(f"\n🌐 View at: http://localhost:8080/#/runs/details/{run_id}")
    print(f"\n📊 The pipeline will:")
    print(f"   1. Preprocess student data (age, marks, passed)")
    print(f"   2. Train Logistic Regression model")
    print(f"   3. Evaluate and display accuracy metrics")

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback

    traceback.print_exc()
