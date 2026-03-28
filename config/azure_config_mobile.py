"""Configuration for Azure DevOps Weekly Status Reporter - Mobile Team."""
import os
from dotenv import load_dotenv

# Load environment variables from OverturOnSite.env or .env
load_dotenv('OverturOnSite.env', override=True)

class AzureDevOpsConfig:
    """Azure DevOps configuration for Mobile team (cross-project)."""

    def __init__(self):
        # Common
        self.organization = os.getenv('AZURE_ORGANIZATION', 'allegionit')
        self.pat_token = os.getenv('AZURE_PAT_TOKEN')

        # User Stories - from Overtur Spec project
        self.project_stories = os.getenv('AZURE_PROJECT_STORIES', 'Overtur Spec')
        self.team_stories = os.getenv('AZURE_TEAM_STORIES', 'Overtur Spec Team')
        self.area_path = os.getenv('AREA_PATH', 'Overtur Spec\\Mobile App\\OnSite')

        # Test Coverage & Pipelines - from Overtur Mobile project
        self.project_mobile = os.getenv('AZURE_PROJECT_MOBILE', 'Overtur Mobile')
        self.team_mobile = os.getenv('AZURE_TEAM_MOBILE', 'Overtur Mobile')
        self.test_plan_id = int(os.getenv('TEST_PLAN_ID', '78042'))
        self.test_suite_id = int(os.getenv('TEST_SUITE_ID', '88592'))
        self.qa_pipeline_id = int(os.getenv('QA_PIPELINE_ID', '989'))
        self.uat_pipeline_id = int(os.getenv('UAT_PIPELINE_ID', '1109'))

        self._validate()

    def _validate(self):
        """Validate that required configuration is present."""
        required = {
            'AZURE_PAT_TOKEN': self.pat_token,
            'AZURE_ORGANIZATION': self.organization,
            'AZURE_PROJECT_STORIES': self.project_stories,
            'AZURE_TEAM_STORIES': self.team_stories,
        }

        missing = [key for key, value in required.items() if not value]
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

# Create global config instance
config = AzureDevOpsConfig()
