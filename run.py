"""
Run the existing pipeline with a new version
"""
import kfp
import time

client = kfp.Client(host="http://localhost:8080")

try:
    # Find the pipeline
    pipelines = client.list_pipelines(page_size=100)
    pipeline_id = None

    for pipeline in pipelines.pipelines:
        if "student-pass-prediction" in pipeline.display_name.lower():
            pipeline_id = pipeline.pipeline_id
            print(f"✅ Found pipeline: {pipeline.display_name}")
            break

    if not pipeline_id:
        print("❌ Pipeline not found. Please upload it first with deploy.py")
        exit(1)

    # Upload new version
    print("📤 Uploading new pipeline version...")
    version = client.upload_pipeline_version(
        pipeline_package_path="pipeline.yaml",
        pipeline_id=pipeline_id,
        pipeline_version_name=f"v{int(time.time())}",
    )

    version_id = version.pipeline_version_id
    print(f"✅ New version uploaded: {version_id}")

    # Get or create experiment
    experiment_name = "ml-pipeline-experiment"
    try:
        experiment = client.create_experiment(name=experiment_name)
        experiment_id = experiment.experiment_id
    except:
        experiments = client.list_experiments(page_size=100)
        for exp in experiments.experiments:
            if exp.display_name == experiment_name:
                experiment_id = exp.experiment_id
                break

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
    print(f"\n📊 This version uses proper KFP v2 artifacts and metrics!")

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback

    traceback.print_exc()
