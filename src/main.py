"""Main entry point for combined HTML report generation."""
import logging
import sys
import webbrowser
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config.azure_config import config as config_spec
from config.azure_config_mobile import config as config_mobile
from src.azure_client import AzureDevOpsClient
from src.data_fetchers import (
    fetch_user_stories,
    fetch_test_coverage,
    fetch_qa_pipeline_runs,
    fetch_uat_pipeline_runs
)
from src.html_report_generator import HtmlReportGenerator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)

logger = logging.getLogger(__name__)


def main():
    """Generate combined HTML report for both teams."""
    try:
        logger.info("=" * 60)
        logger.info("Azure DevOps Combined HTML Report Generator")
        logger.info("=" * 60)

        # ===== OVERTUR SPEC TEAM =====
        logger.info("\n[1/2] Fetching Overtur Spec team data...")
        client_spec = AzureDevOpsClient(config_spec.organization, config_spec.project, config_spec.pat_token)

        overtur_spec_data = {}

        # 1.1 User Stories
        logger.info("  - Fetching user stories...")
        try:
            overtur_spec_data['stories'] = fetch_user_stories(client_spec, config_spec.team, 'Overtur Spec')
        except Exception as e:
            logger.error(f"Failed to fetch user stories: {e}")
            overtur_spec_data['stories'] = {'stories': [], 'iteration_name': 'Unknown', 'total_count': 0, 'state_counts': {}}

        # 1.2 Test Coverage
        logger.info("  - Fetching test coverage...")
        try:
            overtur_spec_data['test_coverage'] = fetch_test_coverage(client_spec, config_spec.test_plan_id, config_spec.test_suite_id)
        except Exception as e:
            logger.error(f"Failed to fetch test coverage: {e}")
            overtur_spec_data['test_coverage'] = {'total': 0, 'automated': [], 'planned': [], 'not_automated': [],
                                                  'cannot_be_automated': [], 'needs_update': [], 'automated_count': 0,
                                                  'planned_count': 0, 'not_automated_count': 0,
                                                  'cannot_be_automated_count': 0, 'needs_update_count': 0,
                                                  'automation_percentage': 0}

        # 1.3 QA Pipeline
        logger.info("  - Fetching QA pipeline runs...")
        try:
            overtur_spec_data['qa_pipeline'] = fetch_qa_pipeline_runs(client_spec, config_spec.qa_pipeline_id)
        except Exception as e:
            logger.error(f"Failed to fetch QA pipeline runs: {e}")
            overtur_spec_data['qa_pipeline'] = {'found': False, 'run': None}

        # 1.4 UAT Pipeline
        logger.info("  - Fetching UAT pipeline runs...")
        try:
            overtur_spec_data['uat_pipeline'] = fetch_uat_pipeline_runs(client_spec, config_spec.uat_pipeline_id)
        except Exception as e:
            logger.error(f"Failed to fetch UAT pipeline runs: {e}")
            overtur_spec_data['uat_pipeline'] = {'found': False, 'run': None}

        # ===== OVERTUR ONSITE (MOBILE) TEAM =====
        logger.info("\n[2/2] Fetching Overtur OnSite team data...")

        # Client for Overtur Spec project (user stories)
        client_mobile_spec = AzureDevOpsClient(config_mobile.organization, config_mobile.project_stories, config_mobile.pat_token)

        # Client for Overtur Mobile project (test coverage, pipelines)
        client_mobile_mobile = AzureDevOpsClient(config_mobile.organization, config_mobile.project_mobile, config_mobile.pat_token)

        overtur_onsite_data = {}

        # 2.1 User Stories (from Overtur Spec project)
        logger.info("  - Fetching user stories...")
        try:
            overtur_onsite_data['stories'] = fetch_user_stories(client_mobile_spec, config_mobile.team_stories, config_mobile.area_path)
        except Exception as e:
            logger.error(f"Failed to fetch user stories: {e}")
            overtur_onsite_data['stories'] = {'stories': [], 'iteration_name': 'Unknown', 'total_count': 0, 'state_counts': {}}

        # 2.2 Test Coverage (from Overtur Mobile project)
        logger.info("  - Fetching test coverage...")
        try:
            overtur_onsite_data['test_coverage'] = fetch_test_coverage(client_mobile_mobile, config_mobile.test_plan_id, config_mobile.test_suite_id)
        except Exception as e:
            logger.error(f"Failed to fetch test coverage: {e}")
            overtur_onsite_data['test_coverage'] = {'total': 0, 'automated': [], 'planned': [], 'not_automated': [],
                                                    'cannot_be_automated': [], 'needs_update': [], 'automated_count': 0,
                                                    'planned_count': 0, 'not_automated_count': 0,
                                                    'cannot_be_automated_count': 0, 'needs_update_count': 0,
                                                    'automation_percentage': 0}

        # 2.3 QA Pipeline (from Overtur Mobile project)
        logger.info("  - Fetching QA pipeline runs...")
        try:
            overtur_onsite_data['qa_pipeline'] = fetch_qa_pipeline_runs(client_mobile_mobile, config_mobile.qa_pipeline_id, is_mobile=True)
        except Exception as e:
            logger.error(f"Failed to fetch QA pipeline runs: {e}")
            overtur_onsite_data['qa_pipeline'] = {'found': False, 'run': None}

        # 2.4 UAT Pipeline (from Overtur Mobile project)
        logger.info("  - Fetching UAT pipeline runs...")
        try:
            overtur_onsite_data['uat_pipeline'] = fetch_uat_pipeline_runs(client_mobile_mobile, config_mobile.uat_pipeline_id, is_mobile=True)
        except Exception as e:
            logger.error(f"Failed to fetch UAT pipeline runs: {e}")
            overtur_onsite_data['uat_pipeline'] = {'found': False, 'run': None}

        # Generate HTML report
        logger.info("\n" + "=" * 60)
        logger.info("Generating combined HTML report...")
        logger.info("=" * 60)

        generator = HtmlReportGenerator()
        html_content = generator.generate_combined_report(overtur_spec_data, overtur_onsite_data)

        # Save report
        output_dir = Path(__file__).parent.parent / 'output'
        output_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = output_dir / f"weekly_status_report_{timestamp}.html"
        generator.save_report(html_content, str(output_path))

        # Auto-launch report in browser
        logger.info("\nOpening report in browser...")
        webbrowser.open(f'file://{output_path.absolute()}')

        logger.info("\n" + "=" * 60)
        logger.info("[SUCCESS] Combined HTML report generated!")
        logger.info(f"Report saved to: {output_path}")
        logger.info("=" * 60)

        return 0

    except Exception as e:
        logger.error(f"\n❌ An error occurred: {e}", exc_info=True)
        return 1


if __name__ == '__main__':
    sys.exit(main())
