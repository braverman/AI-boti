# Assignment: Python Script with LLM API and Tool Integration

## Task Description
Write a Python script that:
1. Calls an LLM API
2. Uses a tool (e.g., computational function)
3. Returns the response back to the LLM

## Requirements
- The script should demonstrate integration between LLM API and custom tools/functions
- The LLM should be able to decide which tools to use based on user input
- Results from tools should be processed and interpreted by the LLM
- The solution should be practical and applicable to real-world scenarios

## Context
The solution should be relevant to IT network management domain, as this aligns with the business focus area.

## Proposed Solution: Web Diagnostics Tool

### Available Diagnostic Functions
- `measure_page_speed(url)` - page loading speed measurement
- `check_ssl_certificate(url)` - SSL certificate validity and expiration
- `validate_html(url)` - HTML/CSS validation
- `check_response_headers(url)` - HTTP headers and status codes
- `analyze_seo_basics(url)` - basic SEO metrics
- `check_mobile_friendly(url)` - responsiveness testing
- `scan_broken_links(url)` - broken links detection on the page

### Workflow
1. **Input:** User provides a web diagnostics request
2. **LLM Decision:** Determines which tests to run based on the request
3. **Diagnostics:** Script executes selected functions
4. **Analysis:** LLM interprets results and suggests improvements

### Usage Examples
- "Check the speed of our website"
- "Is our SSL certificate valid?"
- "Perform a complete website health check for SEO"
- "Does our website have any issues?"
- "Analyze https://example.com for performance problems"

### Technical Components
- `requests` for HTTP requests
- `ssl` and `cryptography` for certificate analysis
- `BeautifulSoup` for HTML parsing and analysis
- `lighthouse` Python wrapper for performance metrics
- Structured outputs for LLM processing
- OpenAI/Anthropic API integration
- JSON-based communication between LLM and tools

## Implementation Approach
- Start with a simple concept that can be easily extended
- Demonstrate clear workflow: User Input → LLM Decision → Tool Execution → LLM Analysis
- Ensure the script shows practical value and usability