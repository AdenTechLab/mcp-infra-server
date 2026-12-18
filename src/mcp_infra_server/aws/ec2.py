import boto3
from botocore.exceptions import BotoCoreError, ClientError, NoCredentialsError


def get_ec2_client():
    """Create an AWS EC2 client."""
    return boto3.client("ec2")


def list_ec2_instances() -> dict:
    """List EC2 instances in the configured AWS region."""

    try:
        ec2 = get_ec2_client()
        paginator = ec2.get_paginator("describe_instances")

        instances = []

        for page in paginator.paginate():
            for reservation in page.get("Reservations", []):
                for instance in reservation.get("Instances", []):
                    instances.append(
                        {
                            "instance_id": instance.get("InstanceId"),
                            "instance_type": instance.get("InstanceType"),
                            "state": instance.get("State", {}).get("Name"),
                            "availability_zone": instance.get("Placement", {}).get(
                                "AvailabilityZone"
                            ),
                            "private_ip": instance.get("PrivateIpAddress"),
                        }
                    )

        return {
            "status": "success",
            "count": len(instances),
            "instances": instances,
        }

    except NoCredentialsError:
        return {
            "status": "error",
            "error": "AWS credentials are unavailable.",
        }

    except ClientError as exc:
        error_code = exc.response["Error"]["Code"]

        return {
            "status": "error",
            "error": f"AWS rejected the request ({error_code}).",
        }

    except BotoCoreError:
        return {
            "status": "error",
            "error": "An AWS SDK error occurred.",
        }
