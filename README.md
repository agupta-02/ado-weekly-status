# Azure DevOps Weekly Status Reporter

Automated Python tool to fetch weekly status data from Azure DevOps and generate formatted Markdown reports.

## Features

- 📊 **User Stories**: Fetch all user stories from the current sprint with state breakdown
- 🧪 **Test Coverage**: Analyze regression test cases with automation status (automated vs manual)
- 🚀 **Pipeline Runs**: Track QA and UAT pipeline runs for the current week
- 📝 **Markdown Reports**: Generate clean, formatted reports with tables and metrics
- ⚡ **Error Handling**: Robust retry logic and graceful failure handling

## Prerequisites

- Python 3.8 or higher
- Azure DevOps Personal Access Token (PAT) with appropriate permissions
- Access to the Azure DevOps project

## Installation

1. **Clone or download this repository**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**:

   Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and fill in your Azure DevOps details:
   ```
   AZURE_PAT_TOKEN=your_personal_access_token
   AZURE_ORGANIZATION=your_organization
   AZURE_PROJECT=Your Project Name
   AZURE_TEAM=Your Team Name
   TEST_PLAN_ID=12345
   TEST_SUITE_ID=67890
   QA_PIPELINE_ID=123
   UAT_BUILD_ID=456789
   ```

## Usage

Run the script to generate a weekly status report:

```bash
python src/main.py
```

The script will:
1. Connect to Azure DevOps using your PAT token
2. Fetch user stories from the current sprint
3. Fetch test cases and categorize by automation status
4. Fetch QA pipeline regression runs from the current week
5. Extract UAT pipeline ID and fetch runs from the current week
6. Generate a formatted Markdown report

## Output

Reports are saved in the `output/` directory:

- `weekly_status_report_YYYYMMDD_HHMMSS.md` - Timestamped report
- `weekly_status_report_latest.md` - Always contains the most recent report

### Sample Report Structure

```markdown
# Weekly Status Report
**Generated:** 2024-03-27 14:30:00
**Week:** 2024-03-25 to 2024-03-31
**Sprint:** Sprint 15

## 1. User Stories in Current Sprint
[Table of user stories with ID, Title, State, Assigned To, Tags]

## 2. Regression Test Coverage
- Total: 150 test cases
- Automated: 120 (80%)
- Not Automated: 30 (20%)

## 3. Pipeline Runs (This Week)
### QA Pipeline - Regression Tests
- Latest run details with status and result

### UAT Pipeline
- Table of all UAT runs this week

## 4. Key Metrics
- Sprint Completion: 65%
- Test Automation Coverage: 80%
- UAT Pipeline Success Rate: 95%
```

## Configuration

### Azure DevOps PAT Token

To create a Personal Access Token:

1. Go to Azure DevOps → User Settings → Personal Access Tokens
2. Click "New Token"
3. Set appropriate permissions:
   - **Work Items**: Read
   - **Test Management**: Read
   - **Build**: Read
4. Copy the token and add it to your `.env` file

**Note**: Keep your PAT token secure and never commit the `.env` file to version control.

### Finding IDs

- **Test Plan ID**: Found in the URL when viewing a test plan: `.../_testPlans/define?planId=35859`
- **Test Suite ID**: Found in the same URL: `...&suiteId=40024`
- **Pipeline ID**: Found in the pipeline URL: `.../_build?definitionId=854`
- **Build ID**: Found in a specific build URL: `.../_build/results?buildId=214515`

## Project Structure

```
Weekly Status Report/
├── config/
│   └── azure_config.py          # Configuration management
│   └── azure_config_mobile.py   # Mobile team configuration
├── src/
│   ├── azure_client.py          # Azure DevOps API client
│   ├── data_fetchers.py         # Data fetching functions
│   ├── html_report_generator.py # HTML report generation
│   ├── utils.py                 # Utility functions
│   └── main.py                  # Entry point (combined report)
├── output/                      # Generated reports
├── .env                         # Your credentials (not in git)
├── OverturSpec.env              # Overtur Spec team credentials
├── OverturOnSite.env            # Overtur OnSite team credentials
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## Troubleshooting

### Authentication Error (401)
- Verify your PAT token is correct in `.env`
- Ensure the token has not expired
- Check that the token has the required permissions

### No Data Returned
- Verify organization, project, and team names are correct
- Check that the current sprint exists and has work items
- Ensure test plan and suite IDs are valid

### Pipeline Runs Not Found
- The script only looks for runs in the current week (Monday-Sunday)
- For QA pipeline, it filters for runs with "Regression" in the name
- Check that pipelines have actually run this week

## Advanced Usage

### Running on a Schedule

**Windows Task Scheduler**:
1. Create a new task
2. Set trigger for weekly execution (e.g., Monday morning)
3. Action: `python C:\path\to\src\main.py`
4. Set working directory to the project root

**Linux/Mac (cron)**:
```bash
# Run every Monday at 9 AM
0 9 * * 1 cd /path/to/project && python src/main.py
```

### Customization

The code is structured to be easily customizable:

- **Add more metrics**: Modify `html_report_generator.py`
- **Change report format**: Update templates in `HtmlReportGenerator` class
- **Fetch additional data**: Add new functions to `data_fetchers.py`
- **Custom date ranges**: Modify `utils.py` date calculation functions

## License

This tool is provided as-is for internal use.

## Support

For issues or questions, please contact the development team or create an issue in the repository.
