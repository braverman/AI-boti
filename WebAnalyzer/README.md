# Web Analyzer

A Python script that integrates LLM APIs with web diagnostic tools for comprehensive website analysis. This tool demonstrates the integration between LLM decision-making and custom diagnostic functions for IT network management and web performance analysis.

## Features

- **LLM-Powered Analysis**: Uses OpenAI GPT or Anthropic Claude to interpret user requests and select appropriate diagnostic tools
- **Comprehensive Web Diagnostics**:
  - Page speed and performance measurement
  - SSL certificate validation and security analysis
  - HTML structure and markup validation
  - HTTP response headers and security analysis
  - SEO optimization analysis
  - Mobile-friendliness testing
  - Broken links detection
- **Intelligent Tool Selection**: LLM determines which tests to run based on natural language requests
- **Professional Reports**: Generates actionable analysis reports with prioritized recommendations
- **Interactive Mode**: Command-line interface for ongoing website analysis
- **Report Storage**: Saves detailed analysis reports in Markdown format

## Installation

1. **Clone or download the project files**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   ```bash
   cp .env.example .env
   ```
   
   Edit the `.env` file and add your API keys:
   - For OpenAI: Add your `OPENAI_API_KEY`
   - For Anthropic: Add your `ANTHROPIC_API_KEY`
   - At least one API key is required

## Configuration

The application can be configured through environment variables in the `.env` file:

### Required Settings
- `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`: At least one LLM API key is required
- `DEFAULT_LLM_PROVIDER`: Set to "openai" or "anthropic" (default: "openai")

### Optional Settings
- `REQUEST_TIMEOUT`: HTTP request timeout in seconds (default: 30)
- `MAX_LINKS_TO_CHECK`: Maximum links to check for broken link analysis (default: 50)
- `SAVE_REPORTS`: Whether to save analysis reports (default: true)
- `REPORTS_DIR`: Directory to save reports (default: "reports")

## Usage

### Interactive Mode
Run the analyzer in interactive mode for ongoing analysis:

```bash
python web_analyzer.py --interactive
```

Example interactions:
```
webanalyzer> Check the speed of https://example.com
webanalyzer> Analyze https://mywebsite.com for SEO issues
webanalyzer> Run a complete health check on https://company.com
webanalyzer> Is the SSL certificate valid for https://secure-site.com?
```

### Command Line Mode
Analyze a specific website with a single command:

```bash
python web_analyzer.py --url https://example.com --request "Check website performance"
python web_analyzer.py --url https://mysite.com --request "Run complete SEO analysis"
```

### Configuration Check
Verify your configuration is correct:

```bash
python web_analyzer.py --config-check
```

## Available Diagnostic Tools

The system includes the following diagnostic functions:

1. **measure_page_speed(url)** - Measures page loading speed and performance metrics
2. **check_ssl_certificate(url)** - Validates SSL certificates and checks expiration dates
3. **validate_html(url)** - Analyzes HTML structure and markup quality
4. **check_response_headers(url)** - Examines HTTP headers and security configurations
5. **analyze_seo_basics(url)** - Evaluates SEO optimization elements
6. **check_mobile_friendly(url)** - Tests mobile responsiveness and viewport settings
7. **scan_broken_links(url)** - Detects broken links on the page
8. **run_comprehensive_analysis(url)** - Executes all diagnostic tools for complete analysis

## Example Requests

The LLM can understand various types of natural language requests:

- **Performance**: "How fast does our website load?", "Check page speed for example.com"
- **Security**: "Is our SSL certificate valid?", "Check security headers"
- **SEO**: "Analyze SEO optimization", "Check if our site is SEO-friendly"
- **General Health**: "Run complete website check", "Analyze all issues with mysite.com"
- **Mobile**: "Is our site mobile-friendly?", "Check responsive design"
- **Links**: "Find broken links", "Check if all links work"

## Output

The analyzer provides:

1. **Real-time Progress**: Shows which diagnostic tools are being executed
2. **Formatted Results**: Displays results in organized panels for each diagnostic test
3. **Comprehensive Analysis**: LLM-generated report with:
   - Executive Summary
   - Key Findings
   - Detailed Analysis
   - Actionable Recommendations
   - Priority Levels (High/Medium/Low)
4. **Saved Reports**: Detailed Markdown reports saved to the reports directory

## Project Structure

```
WebAnalyzer/
├── web_analyzer.py          # Main application script
├── diagnostic_tools.py      # Web diagnostic functions
├── config.py               # Configuration and tool definitions
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── README.md              # This file
├── TASK_DESCRIPTION.md    # Original task specification
└── reports/               # Generated analysis reports (created automatically)
```

## Dependencies

- `requests` - HTTP requests and web scraping
- `beautifulsoup4` - HTML parsing and analysis
- `openai` - OpenAI GPT API integration
- `anthropic` - Anthropic Claude API integration
- `cryptography` - SSL certificate analysis
- `python-dotenv` - Environment variable management
- `rich` - Enhanced terminal output formatting
- `colorama` - Cross-platform colored terminal output
- `validators` - URL validation

## Technical Implementation

### LLM Integration
The application uses structured tool calling (function calling) to allow the LLM to:
- Analyze user requests in natural language
- Select appropriate diagnostic tools
- Execute tools with proper parameters
- Generate comprehensive analysis reports

### Tool Orchestration
1. User provides a natural language request
2. LLM analyzes the request and determines which tools to use
3. Diagnostic tools are executed with extracted parameters
4. Results are collected and formatted
5. LLM generates a comprehensive analysis report
6. Report is displayed and optionally saved

### Security Considerations
- SSL certificate validation using cryptography library
- HTTP security headers analysis
- No sensitive data logging or storage
- Configurable request timeouts to prevent hanging

## Troubleshooting

### Common Issues

1. **API Key Errors**: Ensure your `.env` file contains valid API keys for your chosen LLM provider
2. **Network Timeouts**: Increase `REQUEST_TIMEOUT` in your `.env` file for slow websites
3. **SSL Errors**: Some websites may have SSL configuration issues - this is reported in the analysis
4. **Rate Limits**: Both OpenAI and Anthropic have API rate limits; the tool will report if limits are exceeded

### Getting Help

- Check configuration: `python web_analyzer.py --config-check`
- Run with verbose output by setting `VERBOSE_OUTPUT=true` in your `.env` file
- Review error messages in the terminal output
- Check the generated reports for detailed diagnostic information

## License

This project is provided as-is for educational and professional use in IT network management and web diagnostics.