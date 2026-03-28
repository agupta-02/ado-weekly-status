"""Azure DevOps API client."""
import logging
import time
from functools import wraps
import requests
from requests.auth import HTTPBasicAuth
from requests.exceptions import RequestException

logger = logging.getLogger(__name__)


def retry_on_failure(max_retries=3):
    """
    Decorator to retry API calls with exponential backoff.

    Args:
        max_retries: Maximum number of retry attempts
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    response = func(*args, **kwargs)

                    # Handle rate limiting
                    if response.status_code == 429:
                        sleep_time = 2 ** attempt
                        logger.warning(f"Rate limited. Retrying in {sleep_time}s...")
                        time.sleep(sleep_time)
                        continue

                    response.raise_for_status()
                    return response

                except RequestException as e:
                    if attempt == max_retries - 1:
                        logger.error(f"API call failed after {max_retries} attempts: {e}")
                        raise
                    sleep_time = 2 ** attempt
                    logger.warning(f"Attempt {attempt + 1} failed. Retrying in {sleep_time}s...")
                    time.sleep(sleep_time)

            return None
        return wrapper
    return decorator


class AzureDevOpsClient:
    """Client for interacting with Azure DevOps REST API."""

    def __init__(self, organization, project, pat_token):
        """
        Initialize the Azure DevOps client.

        Args:
            organization: Azure DevOps organization name
            project: Project name
            pat_token: Personal Access Token for authentication
        """
        self.organization = organization
        self.project = project
        self.base_url = f"https://dev.azure.com/{organization}"
        self.testrun_base_url = f"https://vstmr.dev.azure.com/{organization}"
        self.auth = HTTPBasicAuth('', pat_token)
        self.headers = {'Content-Type': 'application/json'}

    @retry_on_failure(max_retries=3)
    def _make_request(self, method, endpoint, is_testrun=False, **kwargs):
        """
        Make an HTTP request to Azure DevOps API.

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            is_testrun: Flag to indicate if the request is for test runs (uses different base URL)
            **kwargs: Additional arguments to pass to requests

        Returns:
            Response object
        """
        url = f"{self.testrun_base_url}/{self.project}{endpoint}" if is_testrun else f"{self.base_url}/{self.project}{endpoint}"
        logger.debug(f"{method} {url}")

        return requests.request(
            method=method,
            url=url,
            auth=self.auth,
            headers=self.headers,
            timeout=30,
            **kwargs
        )

    def get_current_iteration(self, team):
        """
        Get the current iteration for a team.

        Args:
            team: Team name

        Returns:
            dict: Current iteration details
        """
        try:
            endpoint = f"/{team}/_apis/work/teamsettings/iterations?$timeframe=current&api-version=7.1"
            response = self._make_request('GET', endpoint)
            data = response.json()

            if data.get('value'):
                return data['value'][0]

            logger.warning("No current iteration found")
            return None

        except Exception as e:
            logger.error(f"Failed to get current iteration: {e}")
            return None

    def execute_wiql(self, wiql_query):
        """
        Execute a WIQL (Work Item Query Language) query.

        Args:
            wiql_query: WIQL query string

        Returns:
            list: List of work item IDs
        """
        try:
            endpoint = "/_apis/wit/wiql?api-version=7.1"
            payload = {"query": wiql_query}

            response = self._make_request('POST', endpoint, is_testrun=False, json=payload)
            data = response.json()

            work_items = data.get('workItems', [])
            return [item['id'] for item in work_items]

        except Exception as e:
            logger.error(f"WIQL query failed: {e}")
            return []

    def get_work_items(self, work_item_ids, fields=None):
        """
        Get detailed information for work items.

        Args:
            work_item_ids: List of work item IDs
            fields: Optional list of fields to retrieve

        Returns:
            list: List of work item details
        """
        if not work_item_ids:
            return []

        try:
            ids_str = ','.join(map(str, work_item_ids))
            endpoint = f"/_apis/wit/workitems?ids={ids_str}&api-version=7.1"

            if fields:
                fields_str = ','.join(fields)
                endpoint += f"&fields={fields_str}"

            response = self._make_request('GET', endpoint)
            data = response.json()

            return data.get('value', [])

        except Exception as e:
            logger.error(f"Failed to get work items: {e}")
            return []

    def get_test_cases(self, plan_id, suite_id):
        """
        Get test cases from a test plan suite with pagination support.

        Args:
            plan_id: Test plan ID
            suite_id: Test suite ID

        Returns:
            list: List of all test cases (paginated)
        """
        try:
            all_test_cases = []
            continuation_token = None
            page = 1
            max_iterations = 100

            while page <= max_iterations:
                # Build endpoint with continuation token if present
                endpoint = f"/_apis/testplan/Plans/{plan_id}/Suites/{suite_id}/TestCase?api-version=7.1"
                if continuation_token:
                    endpoint += f"&continuationToken={continuation_token}"

                response = self._make_request('GET', endpoint)
                data = response.json()

                # Add test cases from this page
                test_cases = data.get('value', [])
                all_test_cases.extend(test_cases)

                logger.info(f"Fetched page {page}: {len(test_cases)} test cases (total so far: {len(all_test_cases)})")

                # Check for continuation token in RESPONSE HEADERS
                continuation_token_header = response.headers.get('x-ms-continuationtoken')

                if not continuation_token_header:
                    # No more pages
                    logger.info(f"No continuation token found. Completed fetching all test cases: {len(all_test_cases)} total")
                    break

                # Split by ';' and take the first part
                continuation_token = continuation_token_header.split(';')[0]
                logger.info(f"Continuation token found: {continuation_token[:50]}...")
                page += 1

            if page > max_iterations:
                logger.warning(f"Reached max iterations ({max_iterations}). Returning {len(all_test_cases)} test cases.")

            return all_test_cases

        except Exception as e:
            logger.error(f"Failed to get test cases: {e}")
            return []

    def get_pipeline_runs(self, pipeline_id, top=50):
        """
        Get pipeline runs for a specific pipeline.

        Args:
            pipeline_id: Pipeline definition ID
            top: Maximum number of runs to retrieve

        Returns:
            list: List of pipeline runs
        """
        try:
            endpoint = f"/_apis/pipelines/{pipeline_id}/runs?api-version=7.1&$top={top}"
            response = self._make_request('GET', endpoint)
            data = response.json()

            return data.get('value', [])

        except Exception as e:
            logger.error(f"Failed to get pipeline runs: {e}")
            return []

    def get_build_details(self, build_id):
        """
        Get build details to extract pipeline definition ID.

        Args:
            build_id: Build ID

        Returns:
            dict: Build details
        """
        try:
            endpoint = f"/_apis/build/builds/{build_id}?api-version=7.0"
            response = self._make_request('GET', endpoint)
            return response.json()

        except Exception as e:
            logger.error(f"Failed to get build details: {e}")
            return None

    def get_test_runs_by_build(self, build_id):
        """
        Get test runs associated with a build (for JUnit test results).

        Args:
            build_id: Build ID (typically same as pipeline run ID)

        Returns:
            dict: Test results response with resultsForGroup array
        """
        try:
            endpoint = f"/_apis/testresults/resultdetailsbybuild?buildId={build_id}&groupBy=TestRun&api-version=5.2-preview.1"
            response = self._make_request('GET', endpoint, is_testrun=True)
            data = response.json()

            results_for_group = data.get('resultsForGroup', [])
            logger.info(f"Fetched test runs for build {build_id}: {len(results_for_group)} test groups found")

            return data

        except Exception as e:
            logger.error(f"Failed to get test runs for build {build_id}: {e}")
            return {}
