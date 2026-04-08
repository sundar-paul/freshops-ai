"""FreshOps AI — GCP Project Setup. Enables APIs and creates service account."""

import subprocess
import sys

REQUIRED_APIS = [
    "aiplatform.googleapis.com",
    "discoveryengine.googleapis.com",
    "bigquery.googleapis.com",
    "storage.googleapis.com",
    "run.googleapis.com",
    "cloudbuild.googleapis.com",
    "logging.googleapis.com",
    "monitoring.googleapis.com",
    "cloudtrace.googleapis.com",
    "iam.googleapis.com",
    "artifactregistry.googleapis.com",
]

SA_NAME = "freshops-agent-sa"
SA_ROLES = [
    "roles/aiplatform.user",
    "roles/bigquery.dataEditor",
    "roles/bigquery.jobUser",
    "roles/storage.objectViewer",
    "roles/logging.logWriter",
    "roles/cloudtrace.agent",
    "roles/discoveryengine.editor",
]


def get_project_id() -> str:
    result = subprocess.run(
        ["gcloud", "config", "get-value", "project"],
        capture_output=True, text=True, check=True,
    )
    pid = result.stdout.strip()
    if not pid:
        print("❌ No GCP project set. Run: gcloud config set project YOUR_PROJECT_ID")
        sys.exit(1)
    return pid


def main():
    print("=" * 60)
    print("  FreshOps AI — GCP Project Setup")
    print("=" * 60)
    project_id = get_project_id()
    print(f"\n📦 Project: {project_id}\n")

    # Enable APIs
    for api in REQUIRED_APIS:
        name = api.replace(".googleapis.com", "")
        print(f"   ⏳ Enabling {name}...", end=" ", flush=True)
        try:
            subprocess.run(
                ["gcloud", "services", "enable", api, "--project", project_id],
                capture_output=True, text=True, check=True,
            )
            print("✅")
        except subprocess.CalledProcessError as e:
            print(f"❌ {e.stderr.strip()}")

    # Create service account
    sa_email = f"{SA_NAME}@{project_id}.iam.gserviceaccount.com"
    print(f"\n👤 Creating service account: {sa_email}")
    try:
        subprocess.run(
            ["gcloud", "iam", "service-accounts", "create", SA_NAME,
             "--display-name", "FreshOps AI Agent",
             "--project", project_id],
            capture_output=True, text=True, check=True,
        )
        print("   ✅ Created")
    except subprocess.CalledProcessError as e:
        if "already exists" in e.stderr:
            print("   ⚠️  Already exists")
        else:
            print(f"   ❌ {e.stderr.strip()}")

    # Assign roles
    print(f"\n   Assigning {len(SA_ROLES)} IAM roles...")
    for role in SA_ROLES:
        try:
            subprocess.run(
                ["gcloud", "projects", "add-iam-policy-binding", project_id,
                 f"--member=serviceAccount:{sa_email}", f"--role={role}",
                 "--condition=None"],
                capture_output=True, text=True, check=True,
            )
        except subprocess.CalledProcessError:
            pass

    subprocess.run(["gcloud", "config", "set", "compute/region", "europe-west2"],
                    capture_output=True, text=True)

    print(f"\n✅ GCP setup complete. Next: make setup-bigquery\n")


if __name__ == "__main__":
    main()
