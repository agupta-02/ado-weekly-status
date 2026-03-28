"""Data fetching functions for Azure DevOps."""
import logging
from src.utils import get_current_week_range, parse_azure_datetime

logger = logging.getLogger(__name__)


def aggregate_test_results(test_outcome):
    """
    Get test results from web team (single JUnit result).

    Args:
        test_outcome: Test outcome response from Azure DevOps API

    Returns:
        dict: Test metrics from the JUnit test run
    """
    if not test_outcome:
        return {
            'total_tests': 0,
            'passed_tests': 0,
            'failed_tests': 0,
            'has_tests': False
        }

    # Get resultsForGroup array
    results_for_group = test_outcome.get('resultsForGroup', [])

    if not results_for_group:
        logger.warning("No test results found in resultsForGroup")
        return {
            'total_tests': 0,
            'passed_tests': 0,
            'failed_tests': 0,
            'has_tests': False
        }

    # For web, take the first (and only) result
    test_group = results_for_group[0]
    results_by_outcome = test_group.get('resultsCountByOutcome', {})

    # Extract counts from Passed and Failed outcomes
    passed = results_by_outcome.get('Passed', {}).get('count', 0)
    failed = results_by_outcome.get('Failed', {}).get('count', 0)
    total = passed + failed

    group_value = test_group.get('groupByValue', {})
    test_run_name = group_value.get('name', 'Unknown')

    logger.info(f"Found JUnit test run '{test_run_name}' with {total} tests ({passed} passed, {failed} failed)")

    return {
        'total_tests': total,
        'passed_tests': passed,
        'failed_tests': failed,
        'has_tests': total > 0
    }


def aggregate_mobile_test_results(test_outcome, build_name='Unknown'):
    """
    Get test results for mobile team (iOS and Android separately).

    Args:
        test_outcome: Test outcome response from Azure DevOps API
        build_name: Name of the build (default: 'Unknown')

    Returns:
        dict: Test metrics separated by platform
    """
    if not test_outcome:
        return {
            'has_tests': False,
            'platforms': {}
        }

    # Get resultsForGroup array
    results_for_group = test_outcome.get('resultsForGroup', [])

    if not results_for_group:
        logger.warning("No test results found in resultsForGroup")
        return {
            'has_tests': False,
            'platforms': {}
        }

    platforms = {}

    # Determine which platforms were built based on build_name
    build_name_lower = build_name.lower()
    is_both_platforms = 'android_and_ios' in build_name_lower or ('android' in build_name_lower and 'ios' in build_name_lower)
    is_android_only = 'android' in build_name_lower and not is_both_platforms
    is_ios_only = 'ios' in build_name_lower and not is_both_platforms

    if is_both_platforms and len(results_for_group) >= 2:
        # Both platforms: index 0 = Android, index 1 = iOS
        logger.info("Both Android and iOS builds detected")
        platform_mapping = {
            0: 'Android',
            1: 'iOS'
        }

        for index, test_group in enumerate(results_for_group):
            if index not in platform_mapping:
                logger.warning(f"Unexpected test group at index {index}")
                continue

            platform = platform_mapping[index]
            results_by_outcome = test_group.get('resultsCountByOutcome', {})

            # Extract counts from Passed and Failed outcomes
            passed = results_by_outcome.get('Passed', {}).get('count', 0)
            failed = results_by_outcome.get('Failed', {}).get('count', 0)
            total = passed + failed

            group_value = test_group.get('groupByValue', {})
            test_run_name = group_value.get('name', 'Unknown')

            platforms[platform] = {
                'total_tests': total,
                'passed_tests': passed,
                'failed_tests': failed,
                'name': test_run_name
            }

            logger.info(f"Found {platform} test run '{test_run_name}' with {total} tests ({passed} passed, {failed} failed)")

    elif is_android_only and len(results_for_group) >= 1:
        # Android only build
        logger.info("Android-only build detected")
        test_group = results_for_group[0]
        results_by_outcome = test_group.get('resultsCountByOutcome', {})

        # Extract counts for Android
        passed = results_by_outcome.get('Passed', {}).get('count', 0)
        failed = results_by_outcome.get('Failed', {}).get('count', 0)
        total = passed + failed

        group_value = test_group.get('groupByValue', {})
        test_run_name = group_value.get('name', 'Unknown')

        platforms['Android'] = {
            'total_tests': total,
            'passed_tests': passed,
            'failed_tests': failed,
            'name': test_run_name
        }

        # iOS was not built
        platforms['iOS'] = {
            'total_tests': 0,
            'passed_tests': 0,
            'failed_tests': 0,
            'name': 'No iOS build was run this week',
            'no_build': True
        }

        logger.info(f"Found Android test run '{test_run_name}' with {total} tests ({passed} passed, {failed} failed)")
        logger.info("No iOS build found for this run")

    elif is_ios_only and len(results_for_group) >= 1:
        # iOS only build
        logger.info("iOS-only build detected")
        test_group = results_for_group[0]
        results_by_outcome = test_group.get('resultsCountByOutcome', {})

        # Extract counts for iOS
        passed = results_by_outcome.get('Passed', {}).get('count', 0)
        failed = results_by_outcome.get('Failed', {}).get('count', 0)
        total = passed + failed

        group_value = test_group.get('groupByValue', {})
        test_run_name = group_value.get('name', 'Unknown')

        platforms['iOS'] = {
            'total_tests': total,
            'passed_tests': passed,
            'failed_tests': failed,
            'name': test_run_name
        }

        # Android was not built
        platforms['Android'] = {
            'total_tests': 0,
            'passed_tests': 0,
            'failed_tests': 0,
            'name': 'No Android build was run this week',
            'no_build': True
        }

        logger.info(f"Found iOS test run '{test_run_name}' with {total} tests ({passed} passed, {failed} failed)")
        logger.info("No Android build found for this run")

    else:
        logger.warning(f"Could not determine platform configuration from build name: {build_name}")
        return {
            'has_tests': False,
            'platforms': {}
        }

    if platforms:
        return {
            'has_tests': True,
            'platforms': platforms,
            'is_mobile': True
        }
    else:
        logger.warning("No platform test results found")
        return {
            'has_tests': False,
            'platforms': {}
        }


def fetch_user_stories(client, team, area_path='Overtur Spec'):
    """
    Fetch user stories from the current sprint.

    Args:
        client: AzureDevOpsClient instance
        team: Team name
        area_path: Area path filter (default: 'Overtur Spec')

    Returns:
        dict: User stories data with iteration info
    """
    logger.info("Fetching user stories from current sprint...")

    # Get current iteration
    iteration = client.get_current_iteration(team)
    iteration_name = iteration.get('name', 'Unknown') if iteration else 'Unknown'
    iteration_path = iteration.get('path', '') if iteration else ''

    # Build WIQL query with area path parameter
    wiql_query = f"""
    SELECT [System.Id], [System.Title], [System.State], [System.AssignedTo], [System.Tags]
    FROM WorkItems
    WHERE [System.WorkItemType] = 'User Story'
    AND [System.IterationPath] = '{iteration_path}'
    AND [System.AreaPath] = '{area_path}'
    ORDER BY [System.State] ASC, [System.Id] ASC
    """

    # Execute query
    work_item_ids = client.execute_wiql(wiql_query)

    # Get full work item details
    fields = [
        'System.Id',
        'System.Title',
        'System.State',
        'System.AssignedTo',
        'System.Tags',
        'System.WorkItemType'
    ]

    work_items = client.get_work_items(work_item_ids, fields)

    # Process work items
    stories = []
    state_counts = {}

    for item in work_items:
        fields_data = item.get('fields', {})
        state = fields_data.get('System.State', 'Unknown')

        # Count states
        state_counts[state] = state_counts.get(state, 0) + 1

        # Extract assigned to
        assigned_to = fields_data.get('System.AssignedTo', {})
        if isinstance(assigned_to, dict):
            assigned_to = assigned_to.get('displayName', 'Unassigned')
        elif not assigned_to:
            assigned_to = 'Unassigned'

        stories.append({
            'id': item.get('id'),
            'title': fields_data.get('System.Title', 'No Title'),
            'state': state,
            'assigned_to': assigned_to,
            'tags': fields_data.get('System.Tags', '')
        })

    logger.info(f"Found {len(stories)} user stories in iteration '{iteration_name}'")

    return {
        'iteration_name': iteration_name,
        'stories': stories,
        'total_count': len(stories),
        'state_counts': state_counts
    }


def fetch_test_coverage(client, plan_id, suite_id):
    """
    Fetch test case coverage with automation status breakdown.

    Args:
        client: AzureDevOpsClient instance
        plan_id: Test plan ID
        suite_id: Test suite ID

    Returns:
        dict: Test coverage data categorized by automation status
    """
    logger.info(f"Fetching test cases from plan {plan_id}, suite {suite_id}...")

    test_cases = client.get_test_cases(plan_id, suite_id)

    # Get work item IDs to fetch full work item details with custom fields
    work_item_ids = [test.get('workItem', {}).get('id') for test in test_cases if test.get('workItem', {}).get('id')]

    logger.info(f"Fetching full work item details for {len(work_item_ids)} test cases to get Custom.Automatedstatus field...")

    # Fetch work items in batches to avoid URL length limits
    work_items_data = []
    batch_size = 100
    for i in range(0, len(work_item_ids), batch_size):
        batch = work_item_ids[i:i+batch_size]
        logger.info(f"Fetching batch {i//batch_size + 1}: {len(batch)} work items...")
        batch_data = client.get_work_items(batch)
        work_items_data.extend(batch_data)

    logger.info(f"Retrieved {len(work_items_data)} work items total")

    # Create a lookup map for automation status
    automation_status_map = {}
    automated_count_debug = 0
    for wi in work_items_data:
        wi_id = wi.get('id')
        # The custom field is "Custom.Automatedstatus" (lowercase 's')
        custom_automated_status = wi.get('fields', {}).get('Custom.Automatedstatus', 'Not Automated')
        automation_status_map[wi_id] = custom_automated_status
        if custom_automated_status == 'Automated':
            automated_count_debug += 1

    logger.info(f"Found {automated_count_debug} work items with Custom.Automatedstatus = 'Automated' out of {len(work_items_data)} total")

    # Separate arrays for each automation status
    automated = []
    planned = []
    not_automated = []
    cannot_be_automated = []
    needs_update = []

    for test in test_cases:
        work_item_id = test.get('workItem', {}).get('id', 'N/A')
        test_info = {
            'id': work_item_id,
            'name': test.get('workItem', {}).get('name', 'Unknown')
        }

        # Get automation status (defaults to 'Not Automated' if empty/missing)
        automated_status = automation_status_map.get(work_item_id, 'Not Automated')

        # Categorize by exact status value
        if automated_status == 'Automated':
            automated.append(test_info)
        elif automated_status == 'Planned':
            planned.append(test_info)
        elif automated_status == 'Cannot be automated':
            cannot_be_automated.append(test_info)
        elif automated_status == 'Needs Update':
            needs_update.append(test_info)
        else:
            # 'Not Automated', empty, missing, or any other value
            not_automated.append(test_info)

    # Calculate counts
    total = len(test_cases)
    automated_count = len(automated)
    planned_count = len(planned)
    not_automated_count = len(not_automated)
    cannot_be_automated_count = len(cannot_be_automated)
    needs_update_count = len(needs_update)

    # Automation percentage = (Automated ONLY / Total) * 100
    automation_percentage = round((automated_count / total * 100), 1) if total > 0 else 0

    logger.info(f"Total tests: {total} | Automated: {automated_count} ({automation_percentage}%) | Planned: {planned_count} | Not Automated: {not_automated_count} | Cannot be automated: {cannot_be_automated_count} | Needs Update: {needs_update_count}")

    return {
        'total': total,
        'automated': automated,
        'planned': planned,
        'not_automated': not_automated,
        'cannot_be_automated': cannot_be_automated,
        'needs_update': needs_update,
        'automated_count': automated_count,
        'planned_count': planned_count,
        'not_automated_count': not_automated_count,
        'cannot_be_automated_count': cannot_be_automated_count,
        'needs_update_count': needs_update_count,
        'automation_percentage': automation_percentage
    }


def _fetch_pipeline_runs(client, pipeline_id, pipeline_type, name_filter=None, is_mobile=False):
    """
    Generic function to fetch pipeline runs from current week.

    Args:
        client: AzureDevOpsClient instance
        pipeline_id: Pipeline definition ID
        pipeline_type: Type label for logging ("QA" or "UAT")
        name_filter: Optional string to filter run names (case-insensitive)
        is_mobile: If True, use mobile aggregation for iOS/Android separation

    Returns:
        dict: Latest run details or None
    """
    logger.info(f"Fetching {pipeline_type} pipeline runs (pipeline {pipeline_id})...")

    runs = client.get_pipeline_runs(pipeline_id, top=50)
    start_of_week, end_of_week = get_current_week_range()

    filtered_runs = []

    for run in runs:
        run_name = run.get('name', '')

        # Apply name filter if provided
        if name_filter and name_filter.lower() not in run_name.lower():
            continue

        # Check if within current week
        finished_date_str = run.get('finishedDate')
        if not finished_date_str:
            continue

        finished_date = parse_azure_datetime(finished_date_str)
        if not finished_date:
            continue

        if start_of_week <= finished_date <= end_of_week:
            # Only include runs with meaningful result statuses
            result = run.get('result', '').lower()
            if result in ['succeeded', 'failed', 'partiallySucceeded']:
                filtered_runs.append(run)
            else:
                logger.debug(f"Skipping run '{run_name}' with result: {result}")

    # Sort by finished date (most recent first)
    filtered_runs.sort(key=lambda x: x.get('finishedDate', ''), reverse=True)

    if filtered_runs:
        latest_run = filtered_runs[0]

        # Fetch test results for this run
        build_id = latest_run.get('id')  # Pipeline run ID = Build ID
        build_name = latest_run.get('name', 'Unknown')
        logger.info(f"Fetching test runs for latest {pipeline_type} run '{build_name}' (build ID: {build_id})...")
        test_outcome = client.get_test_runs_by_build(build_id)

        # Validate test results
        if not test_outcome:
            logger.warning("Couldn't extract test results for test run")
            return {
                'found': False,
                'run': None
            }

        # Use mobile aggregation for mobile teams
        if is_mobile:
            test_results = aggregate_mobile_test_results(test_outcome, build_name)
        else:
            test_results = aggregate_test_results(test_outcome)

        # Add test results to run data
        latest_run['test_results'] = test_results

        if test_results.get('is_mobile'):
            total_tests = sum(p.get('total_tests', 0) for p in test_results.get('platforms', {}).values())
            logger.info(f"Found latest {pipeline_type} run: {build_name} with {total_tests} tests (iOS + Android)")
        else:
            logger.info(f"Found latest {pipeline_type} run: {build_name} with {test_results.get('total_tests', 0)} tests")

        return {
            'found': True,
            'run': latest_run
        }
    else:
        logger.warning(f"No {pipeline_type} runs found in current week")
        return {
            'found': False,
            'run': None
        }


def fetch_qa_pipeline_runs(client, pipeline_id, is_mobile=False):
    """
    Fetch QA pipeline runs, filtering for Regression runs in the current week.

    Args:
        client: AzureDevOpsClient instance
        pipeline_id: QA pipeline definition ID
        is_mobile: If True, use mobile aggregation for iOS/Android separation

    Returns:
        dict: Latest regression run details or None
    """
    return _fetch_pipeline_runs(
        client=client,
        pipeline_id=pipeline_id,
        pipeline_type="QA",
        name_filter="Regression",
        is_mobile=is_mobile
    )


def fetch_uat_pipeline_runs(client, pipeline_id, is_mobile=False):
    """
    Fetch UAT pipeline runs, filtering for runs in the current week.

    Args:
        client: AzureDevOpsClient instance
        pipeline_id: UAT pipeline definition ID
        is_mobile: If True, use mobile aggregation for iOS/Android separation

    Returns:
        dict: Latest UAT run details or None
    """
    return _fetch_pipeline_runs(
        client=client,
        pipeline_id=pipeline_id,
        pipeline_type="UAT",
        name_filter=None,  # No name filter for UAT
        is_mobile=is_mobile
    )
