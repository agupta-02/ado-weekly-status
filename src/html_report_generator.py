"""HTML report generation with tab support."""
import logging
from datetime import datetime
from src.utils import get_current_week_range, format_date, calculate_percentage

logger = logging.getLogger(__name__)


class HtmlReportGenerator:
    """Generate HTML reports with tabbed interface for multiple teams."""

    def generate_combined_report(self, overtur_spec_data, overtur_onsite_data):
        """
        Generate combined HTML report with tabs for both teams.

        Args:
            overtur_spec_data: Data dict for Overtur Spec team
            overtur_onsite_data: Data dict for Overtur OnSite (Mobile) team

        Returns:
            str: Complete HTML report
        """
        now = datetime.now()
        start_of_week, end_of_week = get_current_week_range()

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Azure DevOps Weekly Status Report</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            line-height: 1.6;
            color: #333;
        }}

        .report-container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
            padding: 40px;
        }}

        h1 {{
            text-align: center;
            color: #1f2937;
            font-size: 2.5rem;
            margin-bottom: 10px;
            font-weight: 700;
        }}

        .generated-date, .week-range {{
            text-align: center;
            color: #6b7280;
            font-size: 0.95rem;
            margin-bottom: 5px;
        }}

        .sprint-name {{
            text-align: center;
            color: #3b82f6;
            font-size: 1.1rem;
            font-weight: 600;
            margin-bottom: 30px;
        }}

        /* Tab Navigation - Centered */
        .tab-buttons {{
            display: flex;
            justify-content: center;
            gap: 10px;
            margin: 30px 0;
            border-bottom: 2px solid #e5e7eb;
            padding-bottom: 0;
        }}

        .tab-button {{
            background: none;
            border: none;
            padding: 12px 30px;
            font-size: 1.1rem;
            font-weight: 600;
            color: #6b7280;
            cursor: pointer;
            border-bottom: 3px solid transparent;
            transition: all 0.3s ease;
            position: relative;
            bottom: -2px;
        }}

        .tab-button:hover {{
            color: #2563eb;
            background: #f3f4f6;
        }}

        .tab-button.active {{
            color: #2563eb;
            border-bottom-color: #2563eb;
        }}

        .tab-content {{
            display: none;
            animation: fadeIn 0.3s ease-in;
        }}

        .tab-content.active {{
            display: block;
        }}

        @keyframes fadeIn {{
            from {{ opacity: 0; }}
            to {{ opacity: 1; }}
        }}

        /* Team Report Sections */
        .team-report {{
            margin-top: 30px;
        }}

        h2 {{
            color: #1f2937;
            font-size: 1.8rem;
            margin-bottom: 10px;
            text-align: center;
        }}

        section {{
            background: #f9fafb;
            border-radius: 8px;
            padding: 25px;
            margin-bottom: 25px;
            border-left: 4px solid #3b82f6;
        }}

        h3 {{
            color: #1f2937;
            font-size: 1.4rem;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        h3::before {{
            content: "▸";
            color: #3b82f6;
            font-size: 1.2rem;
        }}

        h4 {{
            color: #374151;
            font-size: 1.2rem;
            margin-bottom: 15px;
        }}

        /* User Stories Table */
        .stories-table {{
            width: 100%;
            border-collapse: collapse;
            background: white;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        }}

        .stories-table thead {{
            background: linear-gradient(135deg, #2563eb 0%, #3b82f6 100%);
            color: white;
        }}

        .stories-table th {{
            padding: 15px;
            text-align: left;
            font-weight: 600;
            font-size: 0.95rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}

        .stories-table td {{
            padding: 12px 15px;
            border-bottom: 1px solid #e5e7eb;
        }}

        .stories-table tbody tr:hover {{
            background: #f3f4f6;
        }}

        .stories-table tbody tr:last-child td {{
            border-bottom: none;
        }}

        .summary {{
            margin-top: 15px;
            padding: 15px;
            background: #eff6ff;
            border-radius: 6px;
            border-left: 4px solid #3b82f6;
            font-size: 0.95rem;
        }}

        /* Test Coverage */
        .test-breakdown {{
            list-style: none;
            margin: 15px 0;
        }}

        .test-breakdown li {{
            padding: 10px;
            margin-bottom: 8px;
            background: white;
            border-radius: 6px;
            border-left: 3px solid #3b82f6;
            display: flex;
            justify-content: space-between;
        }}

        /* Professional Progress Bar */
        .progress-container {{
            position: relative;
            width: 100%;
            height: 24px;
            background: #e5e7eb;
            border-radius: 12px;
            overflow: hidden;
            margin-top: 15px;
            box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.1);
        }}

        .progress-fill {{
            position: absolute;
            left: 0;
            top: 0;
            height: 100%;
            background: linear-gradient(90deg, #10b981 0%, #059669 100%);
            transition: width 0.3s ease;
            border-radius: 12px 0 0 12px;
        }}

        .progress-fill.full {{
            border-radius: 12px;
        }}

        .progress-remaining {{
            position: absolute;
            right: 0;
            top: 0;
            height: 100%;
            background-image: repeating-linear-gradient(
                45deg,
                #d1fae5 0px,
                #d1fae5 4px,
                #a7f3d0 4px,
                #a7f3d0 8px
            );
            opacity: 0.6;
        }}

        .progress-text {{
            position: absolute;
            width: 100%;
            height: 100%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 0.9rem;
            color: #1f2937;
            text-shadow: 0 1px 2px rgba(255, 255, 255, 0.8);
        }}

        /* Pipeline Sections */
        .pipeline {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 15px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        }}

        .pipeline h4 {{
            color: #1f2937;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #e5e7eb;
        }}

        .pipeline ul {{
            list-style: none;
        }}

        .pipeline li {{
            padding: 8px 0;
            border-bottom: 1px solid #f3f4f6;
        }}

        .pipeline li:last-child {{
            border-bottom: none;
        }}

        .pipeline strong {{
            color: #374151;
            min-width: 150px;
            display: inline-block;
        }}

        /* Status Colors */
        .pass {{
            color: #10b981;
            font-weight: 600;
        }}

        .fail {{
            color: #ef4444;
            font-weight: 600;
        }}

        /* Key Metrics */
        .key-metrics ul {{
            list-style: none;
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 15px;
        }}

        .key-metrics li {{
            background: white;
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid #3b82f6;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        }}

        /* Responsive Design */
        @media (max-width: 768px) {{
            .report-container {{
                padding: 20px;
            }}

            h1 {{
                font-size: 1.8rem;
            }}

            .tab-button {{
                padding: 10px 20px;
                font-size: 1rem;
            }}

            .stories-table {{
                font-size: 0.85rem;
            }}

            .stories-table th,
            .stories-table td {{
                padding: 8px;
            }}

            .key-metrics ul {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>
<body>
    <div class="report-container">
        <h1>Azure DevOps Weekly Status Report</h1>
        <p class="generated-date">Generated: {now.strftime("%Y-%m-%d %H:%M:%S")}</p>
        <p class="week-range">Week: {start_of_week.strftime("%Y-%m-%d")} to {end_of_week.strftime("%Y-%m-%d")}</p>

        <!-- Tab Navigation -->
        <div class="tab-buttons">
            <button class="tab-button active" onclick="openTab(event, 'overtur-spec')">Overtur Spec</button>
            <button class="tab-button" onclick="openTab(event, 'overtur-onsite')">Overtur OnSite</button>
        </div>

        <!-- Tab Content: Overtur Spec -->
        <div id="overtur-spec" class="tab-content active">
{self.generate_team_report_html(overtur_spec_data, "Overtur Spec")}
        </div>

        <!-- Tab Content: Overtur OnSite -->
        <div id="overtur-onsite" class="tab-content">
{self.generate_team_report_html(overtur_onsite_data, "Overtur OnSite")}
        </div>
    </div>

    <script>
        function openTab(evt, tabName) {{
            var i, tabContent, tabButtons;

            tabContent = document.getElementsByClassName("tab-content");
            for (i = 0; i < tabContent.length; i++) {{
                tabContent[i].classList.remove("active");
            }}

            tabButtons = document.getElementsByClassName("tab-button");
            for (i = 0; i < tabButtons.length; i++) {{
                tabButtons[i].classList.remove("active");
            }}

            document.getElementById(tabName).classList.add("active");
            evt.currentTarget.classList.add("active");
        }}
    </script>
</body>
</html>"""
        return html

    def generate_team_report_html(self, data, team_name):
        """Generate HTML for a single team's report."""
        stories_html = self.generate_user_stories_html(data.get('stories', {}))
        test_coverage_html = self.generate_test_coverage_html(data.get('test_coverage', {}))
        pipelines_html = self.generate_pipelines_html(data.get('qa_pipeline', {}), data.get('uat_pipeline', {}))
        metrics_html = self.generate_metrics_html(data.get('stories', {}), data.get('test_coverage', {}),
                                                   data.get('qa_pipeline', {}), data.get('uat_pipeline', {}))

        return f"""
            <div class="team-report">
                <h2>{team_name}</h2>
                <p class="sprint-name">Sprint: {data.get('stories', {}).get('iteration_name', 'Unknown')}</p>

                {stories_html}
                {test_coverage_html}
                {pipelines_html}
                {metrics_html}
            </div>
        """

    def generate_user_stories_html(self, stories_data):
        """Generate HTML for user stories section."""
        stories = stories_data.get('stories', [])
        state_counts = stories_data.get('state_counts', {})
        total_count = stories_data.get('total_count', 0)

        if not stories:
            return '<section class="user-stories"><h3>1. User Stories in Current Sprint</h3><p>No user stories found.</p></section>'

        # Build table rows
        rows_html = ""
        for story in stories:
            rows_html += f"""
                <tr>
                    <td>{story['id']}</td>
                    <td>{story['title']}</td>
                    <td>{story['state']}</td>
                    <td>{story['assigned_to']}</td>
                    <td>{story.get('tags', '-')}</td>
                </tr>
            """

        # Build summary
        summary_parts = [f"Total: {total_count} stories"]
        for state, count in sorted(state_counts.items()):
            summary_parts.append(f"{state}: {count}")
        summary_html = " | ".join(summary_parts)

        return f"""
            <section class="user-stories">
                <h3>1. User Stories in Current Sprint</h3>
                <table class="stories-table">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Title</th>
                            <th>State</th>
                            <th>Assigned To</th>
                            <th>Tags</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows_html}
                    </tbody>
                </table>
                <p class="summary"><strong>Summary:</strong> {summary_html}</p>
            </section>
        """

    def generate_test_coverage_html(self, test_data):
        """Generate HTML for test coverage section."""
        total = test_data.get('total', 0)
        automated_count = test_data.get('automated_count', 0)
        planned_count = test_data.get('planned_count', 0)
        not_automated_count = test_data.get('not_automated_count', 0)
        cannot_be_automated_count = test_data.get('cannot_be_automated_count', 0)
        needs_update_count = test_data.get('needs_update_count', 0)
        automation_percentage = test_data.get('automation_percentage', 0)

        if total == 0:
            return '<section class="test-coverage"><h3>2. Regression Test Coverage</h3><p>No test cases found.</p></section>'

        return f"""
            <section class="test-coverage">
                <h3>2. Regression Test Coverage</h3>
                <p><strong>Total Test Cases:</strong> {total}</p>
                <ul class="test-breakdown">
                    <li><strong>Automated:</strong> {automated_count} ({round((automated_count / total * 100), 1)}%)</li>
                    <li><strong>Planned:</strong> {planned_count} ({round((planned_count / total * 100), 1)}%)</li>
                    <li><strong>Not Automated:</strong> {not_automated_count} ({round((not_automated_count / total * 100), 1)}%)</li>
                    <li><strong>Cannot be automated:</strong> {cannot_be_automated_count} ({round((cannot_be_automated_count / total * 100), 1)}%)</li>
                    <li><strong>Needs Update:</strong> {needs_update_count} ({round((needs_update_count / total * 100), 1)}%)</li>
                </ul>
                <p><strong>Automation Coverage:</strong> {automation_percentage}%</p>
                <div class="progress-container">
                    <div class="progress-fill{' full' if automation_percentage == 100 else ''}" style="width: {automation_percentage}%;"></div>
                    <div class="progress-remaining" style="width: {100 - automation_percentage}%;"></div>
                    <div class="progress-text">{automation_percentage}%</div>
                </div>
            </section>
        """

    def generate_pipelines_html(self, qa_data, uat_data):
        """Generate HTML for pipeline runs section."""
        # QA Pipeline
        qa_html = ""
        if qa_data.get('found') and qa_data.get('run'):
            run = qa_data['run']
            test_results = run.get('test_results', {})

            state_class = "pass" if run.get('state', '').lower() == 'completed' else "fail"
            result_class = "pass" if run.get('result') == 'succeeded' else "fail"

            qa_html = f"""
                <div class="pipeline qa-pipeline">
                    <h4>QA Pipeline - Regression Tests</h4>
                    <ul>
                        <li><strong>Run Name:</strong> {run.get('name', 'Unknown')}</li>
                        <li class="{state_class}"><strong>Status:</strong> {run.get('state', 'Unknown').upper()}</li>
                        <li class="{result_class}"><strong>Result:</strong> {run.get('result', 'Unknown').upper()}</li>
            """

            if test_results.get('has_tests'):
                if test_results.get('is_mobile'):
                    # Mobile: show iOS and Android separately
                    platforms = test_results.get('platforms', {})
                    qa_html += """
                        <li><strong>Tests:</strong></li>
                """
                    for platform, metrics in platforms.items():
                        if metrics.get('no_build'):
                            # Display message for platform that wasn't built
                            qa_html += f"""
                        <li style="margin-left: 20px;"><strong>{platform}:</strong> {metrics.get('name', 'No build')}</li>
                """
                        else:
                            # Display normal test results
                            total = metrics.get('total_tests', 0)
                            passed = metrics.get('passed_tests', 0)
                            failed = metrics.get('failed_tests', 0)
                            pass_rate = calculate_percentage(passed, total)
                            qa_html += f"""
                        <li style="margin-left: 20px;"><strong>{platform}:</strong> {total} total | {passed} passed | {failed} failed ({pass_rate}% pass rate)</li>
                """
                else:
                    # Non-mobile: show single result
                    total = test_results.get('total_tests', 0)
                    passed = test_results.get('passed_tests', 0)
                    failed = test_results.get('failed_tests', 0)
                    pass_rate = calculate_percentage(passed, total)
                    qa_html += f"""
                        <li><strong>Tests:</strong> {total} total | {passed} passed | {failed} failed ({pass_rate}% pass rate)</li>
                """
            else:
                qa_html += """
                        <li><strong>Tests:</strong> No test results available</li>
                """

            qa_html += f"""
                        <li><strong>Finished:</strong> {format_date(run.get('finishedDate'))}</li>
                        <li><strong>Run ID:</strong> {run.get('id', 'N/A')}</li>
                    </ul>
                </div>
            """
        else:
            qa_html = '<div class="pipeline qa-pipeline"><h4>QA Pipeline - Regression Tests</h4><p>No regression runs found in current week.</p></div>'

        # UAT Pipeline
        uat_html = ""
        if uat_data.get('found') and uat_data.get('run'):
            run = uat_data['run']
            test_results = run.get('test_results', {})

            state_class = "pass" if run.get('state', '').lower() == 'completed' else "fail"
            result_class = "pass" if run.get('result') == 'succeeded' else "fail"

            uat_html = f"""
                <div class="pipeline uat-pipeline">
                    <h4>UAT Pipeline</h4>
                    <ul>
                        <li><strong>Run Name:</strong> {run.get('name', 'Unknown')}</li>
                        <li class="{state_class}"><strong>Status:</strong> {run.get('state', 'Unknown').upper()}</li>
                        <li class="{result_class}"><strong>Result:</strong> {run.get('result', 'Unknown').upper()}</li>
            """

            if test_results.get('has_tests'):
                if test_results.get('is_mobile'):
                    # Mobile: show iOS and Android separately
                    platforms = test_results.get('platforms', {})
                    uat_html += """
                        <li><strong>Tests:</strong></li>
                """
                    for platform, metrics in platforms.items():
                        if metrics.get('no_build'):
                            # Display message for platform that wasn't built
                            uat_html += f"""
                        <li style="margin-left: 20px;"><strong>{platform}:</strong> {metrics.get('name', 'No build')}</li>
                """
                        else:
                            # Display normal test results
                            total = metrics.get('total_tests', 0)
                            passed = metrics.get('passed_tests', 0)
                            failed = metrics.get('failed_tests', 0)
                            pass_rate = calculate_percentage(passed, total)
                            uat_html += f"""
                        <li style="margin-left: 20px;"><strong>{platform}:</strong> {total} total | {passed} passed | {failed} failed ({pass_rate}% pass rate)</li>
                """
                else:
                    # Non-mobile: show single result
                    total = test_results.get('total_tests', 0)
                    passed = test_results.get('passed_tests', 0)
                    failed = test_results.get('failed_tests', 0)
                    pass_rate = calculate_percentage(passed, total)
                    uat_html += f"""
                        <li><strong>Tests:</strong> {total} total | {passed} passed | {failed} failed ({pass_rate}% pass rate)</li>
                """
            else:
                uat_html += """
                        <li><strong>Tests:</strong> No test results available</li>
                """

            uat_html += f"""
                        <li><strong>Finished:</strong> {format_date(run.get('finishedDate'))}</li>
                        <li><strong>Run ID:</strong> {run.get('id', 'N/A')}</li>
                    </ul>
                </div>
            """
        else:
            uat_html = '<div class="pipeline uat-pipeline"><h4>UAT Pipeline</h4><p>No UAT pipeline runs found in current week.</p></div>'

        return f"""
            <section class="pipelines">
                <h3>3. Pipeline Runs (This Week)</h3>
                {qa_html}
                {uat_html}
            </section>
        """

    def generate_metrics_html(self, stories_data, test_data, qa_data, uat_data):
        """Generate HTML for key metrics section."""
        state_counts = stories_data.get('state_counts', {})
        total_stories = stories_data.get('total_count', 0)

        closed_count = state_counts.get('Closed', 0)
        sprint_progress = calculate_percentage(closed_count, total_stories)

        automation_percentage = test_data.get('automation_percentage', 0)

        qa_status_html = ""
        if qa_data.get('found') and qa_data.get('run'):
            test_results = qa_data['run'].get('test_results', {})
            if test_results.get('has_tests'):
                if test_results.get('is_mobile'):
                    # Calculate combined pass rate for mobile (iOS + Android)
                    platforms = test_results.get('platforms', {})
                    total = sum(p.get('total_tests', 0) for p in platforms.values())
                    passed = sum(p.get('passed_tests', 0) for p in platforms.values())
                    pass_rate = calculate_percentage(passed, total)
                else:
                    # Non-mobile: single result
                    total = test_results.get('total_tests', 0)
                    passed = test_results.get('passed_tests', 0)
                    pass_rate = calculate_percentage(passed, total)

                qa_status_class = "pass" if pass_rate >= 90 else "fail"
                qa_status_html = f'<li class="{qa_status_class}"><strong>QA Regression:</strong> Ran QA regression this week with a pass rate {pass_rate}%</li>'
            else:
                qa_status_html = '<li><strong>QA Regression:</strong> No QA run was triggered</li>'
        else:
            qa_status_html = '<li><strong>QA Regression:</strong> No QA run was triggered</li>'

        uat_status_html = ""
        if uat_data.get('found') and uat_data.get('run'):
            test_results = uat_data['run'].get('test_results', {})
            if test_results.get('has_tests'):
                if test_results.get('is_mobile'):
                    # Calculate combined pass rate for mobile (iOS + Android)
                    platforms = test_results.get('platforms', {})
                    total = sum(p.get('total_tests', 0) for p in platforms.values())
                    passed = sum(p.get('passed_tests', 0) for p in platforms.values())
                    pass_rate = calculate_percentage(passed, total)
                else:
                    # Non-mobile: single result
                    total = test_results.get('total_tests', 0)
                    passed = test_results.get('passed_tests', 0)
                    pass_rate = calculate_percentage(passed, total)

                uat_status_class = "pass" if pass_rate >= 90 else "fail"
                uat_status_html = f'<li class="{uat_status_class}"><strong>UAT Pipeline:</strong> Ran UAT regression this week with a pass rate {pass_rate}%</li>'
            else:
                uat_status_html = '<li><strong>UAT Pipeline:</strong> No UAT run was triggered</li>'
        else:
            uat_status_html = '<li><strong>UAT Pipeline:</strong> No UAT run was triggered</li>'

        return f"""
            <section class="key-metrics">
                <h3>4. Key Metrics</h3>
                <ul>
                    <li><strong>Sprint Completion:</strong> {closed_count}/{total_stories} stories ({sprint_progress}%)</li>
                    <li><strong>Test Automation Coverage:</strong> {automation_percentage}%</li>
                    {qa_status_html}
                    {uat_status_html}
                </ul>
            </section>
        """

    def save_report(self, content, output_path):
        """Save HTML report to file."""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            logger.info(f"HTML report saved to: {output_path}")
            return output_path
        except Exception as e:
            logger.error(f"Failed to save HTML report: {e}")
            raise
