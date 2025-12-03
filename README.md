# Label Checker

## Overview
This tool scans an entire Google Cloud Organization for resources that are missing mandatory labels required for FinOps compliance. It uses the Cloud Asset Inventory API to efficiently query resources without iterating through projects individually.

## Features
- **Organization-wide Scan**: Automatically detects the Organization ID and scans all projects within it.
- **Mandatory Label Check**: Identifies resources missing specific labels (default: `environment`, `cost-center`, `owner`).
- **Multi-Asset Support**: Scans the following resource types:
  - Compute Engine Instances, Disks, Snapshots, and Images
  - Cloud Storage Buckets
  - Cloud SQL Instances
  - GKE Clusters
  - BigQuery Datasets
  - Pub/Sub Topics and Subscriptions
  - Cloud Functions and Cloud Run Services
  - Artifact Registry Repositories
  - Spanner and Redis Instances
- **CSV Reporting**: Generates a timestamped CSV report (`org_audit_report_YYMMDDHHMMSS.csv`) listing all violations.

## Prerequisites
- Python 3.7+
- Google Cloud SDK (`gcloud`) installed and authenticated.
- The following Google Cloud APIs must be enabled in the project you are running the script from:
  - Cloud Asset API (`cloudasset.googleapis.com`)
  - Cloud Resource Manager API (`cloudresourcemanager.googleapis.com`)
- The user/service account running the script must have `roles/cloudasset.viewer` and `roles/browser` (or equivalent permissions) at the Organization level.

## Installation

1. Clone the repository.
2. Install the required Python dependencies:

```bash
pip install -r requirements.txt
```

## Usage

1. **Authenticate** with Google Cloud credentials:
   ```bash
   gcloud auth application-default login
   ```
   *Alternatively, set the `GOOGLE_APPLICATION_CREDENTIALS` environment variable to a service account key path.*

2. **Run the script**:
   ```bash
   python3 label_checker.py
   ```

3. **Check the output**:
   The script will generate a CSV file in the current directory (e.g., `org_audit_report_251203093000.csv`).

## Configuration
You can customize the audit by modifying the constants in `label_checker.py`:

- **`MANDATORY_LABELS`**: List of label keys to check for. Default values:
  - `environment`
  - `cost-center`
  - `owner`
- **`ASSET_TYPES_TO_SCAN`**: List of Google Cloud asset types to include in the scan. Default values:
  - `compute.googleapis.com/Instance`
  - `compute.googleapis.com/Disk`
  - `compute.googleapis.com/Snapshot`
  - `compute.googleapis.com/Image`
  - `storage.googleapis.com/Bucket`
  - `sqladmin.googleapis.com/Instance`
  - `container.googleapis.com/Cluster`
  - `bigquery.googleapis.com/Dataset`
  - `pubsub.googleapis.com/Topic`
  - `pubsub.googleapis.com/Subscription`
  - `cloudfunctions.googleapis.com/CloudFunction`
  - `run.googleapis.com/Service`
  - `artifactregistry.googleapis.com/Repository`
  - `spanner.googleapis.com/Instance`
  - `redis.googleapis.com/Instance`
