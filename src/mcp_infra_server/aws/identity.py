import boto3
from botocore.exceptions import BotoCoreError, ClientError, NoCredentialsError


def get_aws_identity() -> dict:
    """Return the AWS account and identity used by this server."""

    try:
        sts = boto3.client("sts")
        identity = sts.get_caller_identity()

        return {
            "status": "success",
            "account": identity["Account"],
            "arn": identity["Arn"],
            "user_id": identity["UserId"],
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
