"""Azure DevOps configuration management."""
import os
from dotenv import load_dotenv

# Load environment variables from OverturSpec.env file
load_dotenv('OverturSpec.env', override=True)


class AzureConfig:
    """Configuration for Azure DevOps API access."""

    def __init__(self):
        self.pat_token = os.getenv('AZURE_PAT_TOKEN')
        self.organization = os.getenv('AZURE_ORGANIZATION')
        self.project = os.getenv('AZURE_PROJECT')
        self.team = os.getenv('AZURE_TEAM')
        self.test_plan_id = int(os.getenv('TEST_PLAN_ID', 0))
        self.test_suite_id = int(os.getenv('TEST_SUITE_ID', 0))
        self.qa_pipeline_id = int(os.getenv('QA_PIPELINE_ID', 0))
        self.uat_pipeline_id = int(os.getenv('UAT_PIPELINE_ID', 0))

        self._validate()

    def _validate(self):
        """Validate that required configuration is present."""
        required = {
            'AZURE_PAT_TOKEN': self.pat_token,
            'AZURE_ORGANIZATION': self.organization,
            'AZURE_PROJECT': self.project,
            'AZURE_TEAM': self.team,
        }

        missing = [key for key, value in required.items() if not value]
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")


# Global configuration instance
config = AzureConfig()
