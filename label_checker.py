# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
Google Cloud FinOps Audit - Organization Level Label Checker.

This script scans an entire Google Cloud Organization for resources that are missing
mandatory labels required for FinOps compliance (e.g., environment, cost-center, owner).
It uses the Cloud Asset Inventory API to efficiently query resources without iterating
through projects individually.
"""

import csv
import logging
import sys
from datetime import datetime
from typing import List

from google.cloud import asset_v1
from google.cloud import resourcemanager_v3

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

# Constants
MANDATORY_LABELS = ["environment", "cost-center", "owner"]
ASSET_TYPES_TO_SCAN = [
    "compute.googleapis.com/Instance",
    "compute.googleapis.com/Disk",
    "compute.googleapis.com/Snapshot",
    "compute.googleapis.com/Image",
    "storage.googleapis.com/Bucket",
    "sqladmin.googleapis.com/Instance",
    "container.googleapis.com/Cluster",
    "bigquery.googleapis.com/Dataset",
    "pubsub.googleapis.com/Topic",
    "pubsub.googleapis.com/Subscription",
    "cloudfunctions.googleapis.com/CloudFunction",
    "run.googleapis.com/Service",
    "artifactregistry.googleapis.com/Repository",
    "spanner.googleapis.com/Instance",
    "redis.googleapis.com/Instance"
]


def get_organization_id() -> str:
    """Retrieves the first active Organization ID found for the authenticated user.

    Returns:
        str: The Organization ID (number).

    Raises:
        RuntimeError: If no organization is found or an API error occurs.
    """
    try:
        crm_client = resourcemanager_v3.OrganizationsClient()
        request = resourcemanager_v3.SearchOrganizationsRequest(query="")
        page_result = crm_client.search_organizations(request=request)

        for org in page_result:
            # org.name format is "organizations/123456789"
            return org.name.split("/")[1]

        raise RuntimeError("No Organization found for the current credentials.")
    except Exception as e:
        raise RuntimeError(f"Failed to retrieve Organization ID: {e}") from e


def export_missing_labels(
    org_id: str,
    mandatory_labels: List[str],
    output_file: str = "org_audit_report.csv"
) -> None:
    """Scans an Organization for resources missing mandatory labels and exports to CSV.

    Args:
        org_id: The Google Cloud Organization ID to scan.
        mandatory_labels: A list of label keys that must be present.
        output_file: The path to the output CSV file.
    """
    client = asset_v1.AssetServiceClient()
    scope = f"organizations/{org_id}"

    # Construct Query: NOT labels.key:* OR NOT labels.key2:*
    query_parts = [f"NOT labels.{label}:*" for label in mandatory_labels]
    query = " OR ".join(query_parts)

    logger.info("Starting Audit for Scope: %s", scope)
    logger.info("Checking for missing labels: %s", mandatory_labels)
    logger.debug("Query: %s", query)

    try:
        response = client.search_all_resources(
            request={
                "scope": scope,
                "query": query,
                "asset_types": ASSET_TYPES_TO_SCAN,
                "read_mask": "name,assetType,displayName,labels,parentFullResourceName"
            }
        )
    except Exception as e:
        logger.error("Failed to execute Cloud Asset Inventory search: %s", e)
        return

    violation_count = 0

    try:
        with open(output_file, mode='w', newline='', encoding='utf-8') as csv_file:
            fieldnames = [
                'Resource Name',
                'Asset Type',
                'Parent Project',
                'Missing Labels',
                'Current Labels'
            ]
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            writer.writeheader()

            for resource in response:
                violation_count += 1

                current_labels = resource.labels if resource.labels else {}
                missing = [
                    label for label in mandatory_labels if label not in current_labels
                ]

                writer.writerow({
                    'Resource Name': resource.display_name,
                    'Asset Type': resource.asset_type,
                    'Parent Project': resource.parent_full_resource_name,
                    'Missing Labels': ", ".join(missing),
                    # Convert to dict for cleaner string representation
                    'Current Labels': str(dict(current_labels))
                })

                if violation_count % 1000 == 0:
                    logger.info("Processed %d violations so far...", violation_count)

        logger.info("Audit Complete. Total Violations Found: %d", violation_count)
        logger.info("Report saved to: %s", output_file)

    except IOError as e:
        logger.error("Failed to write to output file %s: %s", output_file, e)


def main() -> None:
    """Main execution entry point."""
    try:
        logger.info("Attempting to retrieve Organization ID programmatically...")
        org_id = get_organization_id()
        logger.info("Found Organization ID: %s", org_id)

        timestamp = datetime.now().strftime("%y%m%d%H%M%S")
        output_filename = f"org_audit_report_{timestamp}.csv"

        export_missing_labels(org_id, MANDATORY_LABELS, output_file=output_filename)

    except Exception as e:
        logger.critical("An unexpected error occurred: %s", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
