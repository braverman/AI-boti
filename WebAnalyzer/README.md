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

   ### Option A: Using pip (traditional)
   ```bash
   pip install -r requirements.txt
   ```

   ### Option B: Using uv (faster, modern)
   ```bash
   uv pip install -r requirements.txt
   ```

   Or for a clean virtual environment with uv:
   ```bash
   uv venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   uv pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   ```bash
   cp .env.example .env
   ```
   
   Edit the `.env` file based on your chosen LLM provider:
   - **For OpenAI**: Add your `OPENAI_API_KEY` and set `DEFAULT_LLM_PROVIDER=openai`
   - **For Anthropic**: Add your `ANTHROPIC_API_KEY` and set `DEFAULT_LLM_PROVIDER=anthropic`
   - **For Ollama** (local): Set `DEFAULT_LLM_PROVIDER=ollama` (no API key required!)

## Configuration

The application can be configured through environment variables in the `.env` file:

### LLM Provider Settings
Choose one of the following LLM providers:

#### Cloud Providers (require API keys)
- `OPENAI_API_KEY`: Required when using OpenAI GPT models
- `ANTHROPIC_API_KEY`: Required when using Anthropic Claude models

#### Local Provider (no API key required)
- **Ollama**: Run LLMs locally using Docker - no API keys needed!

Set your preferred provider:
- `DEFAULT_LLM_PROVIDER`: Set to "openai", "anthropic", or "ollama" (default: "openai")

### Ollama Configuration (for local Docker deployment)
- `OLLAMA_BASE_URL`: URL of your Ollama server (default: "http://localhost:11434")
- `OLLAMA_MODEL`: Model to use (default: "llama3.1")
- `OLLAMA_MAX_TOKENS`: Maximum tokens per response (default: 2000)
- `OLLAMA_TEMPERATURE`: Response creativity (0.0-1.0, default: 0.7)

### Other Settings
- `REQUEST_TIMEOUT`: HTTP request timeout in seconds (default: 30)
- `MAX_LINKS_TO_CHECK`: Maximum links to check for broken link analysis (default: 50)
- `SAVE_REPORTS`: Whether to save analysis reports (default: true)
- `REPORTS_DIR`: Directory to save reports (default: "reports")

## Setting Up Ollama (Local LLM)

If you want to run the Web Analyzer completely offline without API keys, you can use Ollama with Docker:

### 1. Install Docker
Make sure Docker is installed on your system.

### 2. Run Ollama in Docker
```bash
# Start Ollama server
docker run -d -v ollama:/root/.ollama -p 11434:11434 --name ollama ollama/ollama

# Pull a model (e.g., Llama 3.1)
docker exec -it ollama ollama pull llama3.1

# Alternative models you can try:
# docker exec -it ollama ollama pull llama3.2
# docker exec -it ollama ollama pull mistral
# docker exec -it ollama ollama pull codellama
```

### 3. Configure Web Analyzer for Ollama
Set your `.env` file to use Ollama:
```bash
DEFAULT_LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1
```

### 4. Verify Ollama is Running
```bash
# Check if Ollama is responding
curl http://localhost:11434/api/tags

# Or use the configuration check
python web_analyzer.py --config-check
```

### Benefits of Using Ollama
- ✅ **No API costs** - Run completely free
- ✅ **Privacy** - All data stays on your machine  
- ✅ **Offline capability** - Works without internet
- ✅ **No rate limits** - Process as many requests as you want
- ✅ **Model choice** - Choose from many open-source models

## Usage

### Interactive Mode
Run the analyzer in interactive mode for ongoing analysis:

```bash
# Using Python directly
python web_analyzer.py --interactive

# Using uv (if installed with uv)
uv run web_analyzer.py --interactive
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
# Using Python directly
python web_analyzer.py --url https://example.com --request "Check website performance"
python web_analyzer.py --url https://mysite.com --request "Run complete SEO analysis"

# Using uv
uv run web_analyzer.py --url https://example.com --request "Check website performance"
uv run web_analyzer.py --url https://mysite.com --request "Run complete SEO analysis"
```

### Configuration Check
Verify your configuration is correct:

```bash
# Using Python directly
python web_analyzer.py --config-check

# Using uv
uv run web_analyzer.py --config-check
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
- `ollama` - Ollama local LLM integration
- `cryptography` - SSL certificate analysis
- `python-dotenv` - Environment variable management
- `rich` - Enhanced terminal output formatting
- `colorama` - Cross-platform colored terminal output
- `validators` - URL validation

## Technical Implementation

### LLM Integration
The application supports three LLM providers with structured tool calling:

**Cloud Providers** (OpenAI & Anthropic):
- Native function calling support
- High-quality responses
- Requires API keys and internet

**Local Provider** (Ollama):
- Runs completely offline
- No API costs or rate limits
- Tool calling via prompt engineering
- Multiple model options (Llama, Mistral, CodeLlama, etc.)

All providers can:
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

- Check configuration: `python web_analyzer.py --config-check` or `uv run web_analyzer.py --config-check`
- Run with verbose output by setting `VERBOSE_OUTPUT=true` in your `.env` file
- Review error messages in the terminal output
- Check the generated reports for detailed diagnostic information

## License

This project is provided as-is for educational and professional use in IT network management and web diagnostics.