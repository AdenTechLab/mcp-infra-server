# MCP Infrastructure Server

A Python-based Model Context Protocol (MCP) server that connects AI assistants to AWS infrastructure through controlled, read-only tools.

The project demonstrates how to build an MCP server using Python, FastMCP and Boto3, allowing an MCP-compatible client to inspect AWS infrastructure through a structured tool interface.

## Project Overview

The MCP Infrastructure Server provides a foundation for AI-assisted AWS infrastructure discovery.

It currently supports:

- AWS account identity discovery.
- EC2 instance discovery.
- S3 bucket discovery.
- MCP tool registration and invocation.
- AWS API error handling.
- Automated unit and integration testing.

The project focuses on secure cloud access, modular Python development and practical AWS integration.

## Architecture

```text
       MCP Client
           |
           v
    FastMCP Server
           |
    -------------------
    |        |        |
   STS      EC2      S3
    |        |        |
    -------------------
           |
        Boto3
           |
       AWS APIs
```

The MCP client communicates with the FastMCP server, which exposes registered tools. These tools use Boto3 to interact with AWS services.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Application development |
| FastMCP | MCP server and tool integration |
| Boto3 | AWS SDK |
| AWS STS | Identity discovery |
| Amazon EC2 | Instance discovery |
| Amazon S3 | Bucket discovery |
| Pytest | Automated testing |
| pytest-asyncio | Asynchronous testing |
| Ruff | Code formatting and linting |
| uv | Python dependency management |

## Available MCP Tools

| Tool | Description |
|---|---|
| `health_check` | Checks server health and version |
| `get_aws_identity` | Retrieves the AWS caller identity |
| `list_ec2_instances` | Discovers EC2 instances and their basic properties |
| `list_s3_buckets` | Lists S3 buckets, creation dates and regions |

### AWS Identity Discovery

Uses AWS STS to retrieve information about the identity used by the application.

### EC2 Discovery

Uses the EC2 `DescribeInstances` API to retrieve:

- Instance ID
- Instance type
- Instance state
- Availability Zone
- Private IP address

### S3 Discovery

Uses the S3 `ListBuckets` and `GetBucketLocation` APIs to retrieve:

- Bucket name
- Creation date
- AWS region

All currently implemented AWS discovery operations are read-only.

## Project Structure

```text
mcp-infra-server/
│
├── src/
│   └── mcp_infra_server/
│       ├── __init__.py
│       ├── server.py
│       │
│       ├── aws/
│       │   ├── __init__.py
│       │   ├── identity.py
│       │   ├── ec2.py
│       │   └── s3.py
│       │
│       ├── core/
│       │   └── __init__.py
│       │
│       └── tools/
│           ├── __init__.py
│           └── health.py
│
├── tests/
│   ├── test_health.py
│   ├── test_mcp_server.py
│   ├── test_aws_identity.py
│   ├── test_ec2.py
│   ├── test_s3.py
│   ├── test_mcp_ec2_live.py
│   └── test_mcp_s3_live.py
│
├── pyproject.toml
├── README.md
└── LICENSE
```

## Getting Started

### Prerequisites

- Python 3.12 or later
- uv
- AWS CLI
- An AWS account
- AWS credentials with the required read permissions

### Installation

Clone the repository:

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd mcp-infra-server
```

Install dependencies:

```bash
uv sync
```

### Configure AWS Credentials

Configure an AWS CLI profile with appropriate permissions.

For example:

```bash
aws configure --profile mcp-infra
```

Set the AWS profile and region:

```bash
export AWS_PROFILE=mcp-infra
export AWS_DEFAULT_REGION=eu-north-1
```

Verify the active AWS identity:

```bash
aws sts get-caller-identity
```

Do not commit AWS credentials, access keys or other secrets to the repository.

### Run the MCP Server

```bash
uv run mcp-infra-server
```

The server starts using the configured FastMCP transport.

## Testing

The project uses Pytest for automated testing.

Run the complete test suite:

```bash
uv run pytest -v
```

Run the linting checks:

```bash
uv run ruff check .
```

Check formatting:

```bash
uv run ruff format --check .
```

### Live AWS Integration Tests

The project also includes live integration tests for EC2 and S3 discovery.

Run the EC2 test:

```bash
uv run pytest -v -s tests/test_mcp_ec2_live.py
```

Run the S3 test:

```bash
uv run pytest -v -s tests/test_mcp_s3_live.py
```

Live tests require valid AWS credentials and may make AWS API requests. They are separate from the mocked automated tests.

## Security Considerations

Security is an important part of this project.

Current design considerations include:

- Read-only AWS discovery operations.
- AWS CLI profile-based authentication.
- No hardcoded AWS credentials.
- Separation of AWS service logic into individual modules.
- Handling of missing credentials and AWS API errors.
- Automated testing of failure scenarios.

For production use, AWS access should be provided through a dedicated IAM role or identity with only the permissions required by the application.

## Development Roadmap

The following improvements are planned and are not yet implemented:

- [ ] Structured application logging and audit events
- [ ] Configuration management using Pydantic Settings
- [ ] Additional security and input validation
- [ ] Docker containerisation
- [ ] Docker Compose configuration
- [ ] GitHub Actions CI/CD
- [ ] Trivy vulnerability scanning
- [ ] Terraform infrastructure deployment
- [ ] Expanded IAM security analysis
- [ ] Comprehensive architecture and deployment documentation

## Learning Objectives

This project is designed to demonstrate practical experience with:

- Model Context Protocol development.
- Python application architecture.
- AWS SDK integration.
- Cloud infrastructure discovery.
- AWS identity and access management concepts.
- Automated testing and code quality.
- Cloud security and DevSecOps practices.

## Author

**Aden Ibrahim**

GitHub: https://github.com/AdenTechLab

