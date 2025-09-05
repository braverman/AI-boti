#!/usr/bin/env python3

import json
import sys
import argparse
import os
from datetime import datetime
from pathlib import Path

import requests
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.progress import Progress
from colorama import init, Fore, Style

from diagnostic_tools import WebDiagnosticTools
from config import Config, AVAILABLE_TOOLS

# Initialize colorama for cross-platform colored output
init(autoreset=True)

class WebAnalyzer:
    def __init__(self):
        self.console = Console()
        self.diagnostic_tools = WebDiagnosticTools(timeout=Config.REQUEST_TIMEOUT)
        
        # Validate configuration
        config_errors = Config.validate_config()
        if config_errors:
            self.console.print(f"[red]Configuration errors:[/red]")
            for error in config_errors:
                self.console.print(f"[red]- {error}[/red]")
            sys.exit(1)
        
        # Initialize LLM client
        self.llm_provider = Config.DEFAULT_LLM_PROVIDER
        self._init_llm_client()
    
    def _init_llm_client(self):
        """Initialize the appropriate LLM client"""
        llm_config = Config.get_llm_config(self.llm_provider)
        
        if self.llm_provider == 'openai':
            try:
                import openai
                self.llm_client = openai.OpenAI(api_key=llm_config['api_key'])
                self.model = llm_config['model']
            except ImportError:
                raise ImportError("OpenAI package not found. Install with: pip install openai")
        elif self.llm_provider == 'anthropic':
            try:
                import anthropic
                self.llm_client = anthropic.Anthropic(api_key=llm_config['api_key'])
                self.model = llm_config['model']
            except ImportError:
                raise ImportError("Anthropic package not found. Install with: pip install anthropic")
        elif self.llm_provider == 'ollama':
            # Ollama uses direct HTTP requests, no specific client needed
            self.llm_client = None
            self.model = llm_config['model']
            self.ollama_base_url = llm_config['base_url']
        
        self.llm_config = llm_config
    
    def _call_llm(self, messages, tools=None):
        """Make a call to the LLM with optional tool support"""
        try:
            if self.llm_provider == 'openai':
                kwargs = {
                    'model': self.model,
                    'messages': messages,
                    'max_tokens': self.llm_config['max_tokens'],
                    'temperature': self.llm_config['temperature']
                }
                
                if tools:
                    kwargs['tools'] = tools
                    kwargs['tool_choice'] = 'auto'
                
                response = self.llm_client.chat.completions.create(**kwargs)
                return response
                
            elif self.llm_provider == 'anthropic':
                kwargs = {
                    'model': self.model,
                    'messages': messages,
                    'max_tokens': self.llm_config['max_tokens'],
                    'temperature': self.llm_config['temperature']
                }
                
                if tools:
                    kwargs['tools'] = tools
                
                response = self.llm_client.messages.create(**kwargs)
                return response
                
            elif self.llm_provider == 'ollama':
                return self._call_ollama(messages, tools)
                
        except Exception as e:
            self.console.print(f"[red]Error calling LLM: {str(e)}[/red]")
            return None
    
    def _call_ollama(self, messages, tools=None):
        """Make a call to Ollama API"""
        try:
            # Convert messages format for Ollama
            prompt = self._convert_messages_to_ollama_prompt(messages)
            
            # Add tools information to prompt if provided
            if tools:
                tools_text = "\n\nAvailable tools:\n"
                for tool in tools:
                    if isinstance(tool, dict) and 'function' in tool:
                        tool_info = tool['function']
                    else:
                        tool_info = tool
                    tools_text += f"- {tool_info.get('name', 'unknown')}: {tool_info.get('description', '')}\n"
                
                prompt += tools_text
                prompt += "\n\nIf you need to use a tool, respond with a JSON object containing 'tool_calls' with the tool name and parameters."
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": self.llm_config['temperature'],
                    "num_predict": self.llm_config['max_tokens']
                }
            }
            
            response = requests.post(
                f"{self.ollama_base_url}/api/generate",
                json=payload,
                timeout=Config.OLLAMA_TIMEOUT
            )
            response.raise_for_status()
            
            result = response.json()
            return self._create_ollama_response_object(result, tools is not None)
            
        except Exception as e:
            self.console.print(f"[red]Error calling Ollama: {str(e)}[/red]")
            return None
    
    def _convert_messages_to_ollama_prompt(self, messages):
        """Convert OpenAI-style messages to a single prompt for Ollama"""
        prompt = ""
        for message in messages:
            role = message.get('role', '')
            content = message.get('content', '')
            
            if role == 'system':
                prompt += f"System: {content}\n\n"
            elif role == 'user':
                prompt += f"User: {content}\n\n"
            elif role == 'assistant':
                prompt += f"Assistant: {content}\n\n"
        
        prompt += "Assistant: "
        return prompt
    
    def _create_ollama_response_object(self, result, has_tools):
        """Create a response object compatible with OpenAI/Anthropic format"""
        response_text = result.get('response', '')
        
        # Simple mock object to match expected interface for text responses
        class OllamaMessage:
            def __init__(self, text):
                self.content = text
        
        class OllamaChoice:
            def __init__(self, message):
                self.message = message
        
        class OllamaResponse:
            def __init__(self, text):
                self.choices = [OllamaChoice(OllamaMessage(text))]
        
        return OllamaResponse(response_text)
    
    def _execute_diagnostic_tool(self, tool_name, parameters):
        """Execute a diagnostic tool function"""
        tool_method = getattr(self.diagnostic_tools, tool_name, None)
        if not tool_method:
            return {"error": f"Tool '{tool_name}' not found"}
        
        try:
            return tool_method(**parameters)
        except Exception as e:
            return {"error": f"Tool execution failed: {str(e)}"}
    
    def analyze_request(self, user_request, url=None):
        """Analyze user request and determine which tools to use"""
        
        if self.llm_provider == 'ollama':
            # For Ollama, use structured text responses instead of function calling
            system_prompt = """You are a web diagnostics expert assistant. Analyze user requests and decide which diagnostic tools to use.

Available diagnostic tools:
- measure_page_speed: Check loading speed and performance
- check_ssl_certificate: Validate SSL certificates and security  
- validate_html: Check HTML structure and markup quality
- check_response_headers: Analyze HTTP headers and security
- analyze_seo_basics: Check SEO optimization elements
- check_mobile_friendly: Test mobile responsiveness
- scan_broken_links: Find broken links on the page
- run_comprehensive_analysis: Run all tests for complete health check

Based on the user's request, respond with EXACTLY this format:
TOOL_CALL: tool_name
URL: extracted_url_here

For example:
TOOL_CALL: run_comprehensive_analysis
URL: https://example.com

If they ask for a "complete check" or "health check", use run_comprehensive_analysis. For specific issues, use targeted tools."""

            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Request: {user_request}" + (f"\nURL: {url}" if url else "")}
            ]
            
            response = self._call_llm(messages)
            
            if not response:
                return None, "Failed to get response from LLM"
            
            # Parse the structured response
            return self._parse_ollama_tool_response(response)
        
        # For OpenAI/Anthropic, use native function calling
        system_prompt = """You are a web diagnostics expert assistant. Your job is to analyze user requests about website performance, security, SEO, and general health checks, then decide which diagnostic tools to use.

Available diagnostic tools:
- measure_page_speed: Check loading speed and performance
- check_ssl_certificate: Validate SSL certificates and security
- validate_html: Check HTML structure and markup quality
- check_response_headers: Analyze HTTP headers and security
- analyze_seo_basics: Check SEO optimization elements
- check_mobile_friendly: Test mobile responsiveness
- scan_broken_links: Find broken links on the page
- run_comprehensive_analysis: Run all tests for complete health check

Based on the user's request, determine which tools to use. If they ask for a "complete check" or "health check", use run_comprehensive_analysis. For specific issues, use targeted tools.

Always extract or ask for the URL if not provided. Respond with tool calls as needed."""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Request: {user_request}" + (f"\nURL: {url}" if url else "")}
        ]
        
        # Convert tools to appropriate format based on provider
        if self.llm_provider == 'openai':
            formatted_tools = [{"type": "function", "function": tool} for tool in AVAILABLE_TOOLS]
        elif self.llm_provider == 'anthropic':
            formatted_tools = AVAILABLE_TOOLS
        
        response = self._call_llm(messages, tools=formatted_tools)
        
        if not response:
            return None, "Failed to get response from LLM"
        
        return response, None
    
    def _parse_ollama_tool_response(self, response):
        """Parse Ollama's structured text response into tool calls"""
        try:
            # Get the response text
            if hasattr(response, 'choices') and response.choices:
                response_text = response.choices[0].message.content
            else:
                response_text = str(response)
            
            self.console.print(f"[dim]LLM Response: {response_text}[/dim]")
            
            # Parse the structured response
            import re
            
            tool_match = re.search(r'TOOL_CALL:\s*(\w+)', response_text)
            url_match = re.search(r'URL:\s*(https?://[^\s\n]+)', response_text)
            
            if not tool_match:
                return None, "LLM did not specify a tool to use"
            
            tool_name = tool_match.group(1)
            
            if not url_match:
                return None, "LLM did not specify a URL"
            
            url = url_match.group(1)
            
            # Create a mock response compatible with the existing processing
            class MockFunction:
                def __init__(self, name, params):
                    self.name = name
                    import json
                    self.arguments = json.dumps(params)
            
            class MockToolCall:
                def __init__(self, name, params):
                    self.function = MockFunction(name, params)
            
            class MockMessage:
                def __init__(self, name, params):
                    self.tool_calls = [MockToolCall(name, params)]
            
            class MockChoice:
                def __init__(self, name, params):
                    self.message = MockMessage(name, params)
            
            class MockResponse:
                def __init__(self, name, params):
                    self.choices = [MockChoice(name, params)]
            
            return MockResponse(tool_name, {'url': url}), None
            
        except Exception as e:
            return None, f"Error parsing LLM response: {str(e)}"
    
    def process_llm_response(self, response):
        """Process LLM response and execute any requested tools"""
        results = []
        
        if self.llm_provider == 'openai' or self.llm_provider == 'ollama':
            message = response.choices[0].message
            
            if hasattr(message, 'tool_calls') and message.tool_calls:
                for tool_call in message.tool_calls:
                    tool_name = tool_call.function.name
                    try:
                        parameters = json.loads(tool_call.function.arguments)
                    except json.JSONDecodeError:
                        results.append({"error": f"Invalid JSON in tool call: {tool_call.function.arguments}"})
                        continue
                    
                    self.console.print(f"[blue]Executing {tool_name}...[/blue]")
                    result = self._execute_diagnostic_tool(tool_name, parameters)
                    results.append({"tool": tool_name, "result": result})
            
        elif self.llm_provider == 'anthropic':
            if hasattr(response, 'content'):
                for content_block in response.content:
                    if content_block.type == 'tool_use':
                        tool_name = content_block.name
                        parameters = content_block.input
                        
                        self.console.print(f"[blue]Executing {tool_name}...[/blue]")
                        result = self._execute_diagnostic_tool(tool_name, parameters)
                        results.append({"tool": tool_name, "result": result})
        
        return results
    
    def generate_analysis_report(self, user_request, tool_results):
        """Generate a comprehensive analysis report using LLM"""
        
        system_prompt = """You are a web diagnostics expert. Analyze the diagnostic tool results and provide a comprehensive, actionable report.

Structure your response as:
1. **Executive Summary** - Overall website health status
2. **Key Findings** - Most important issues discovered
3. **Detailed Analysis** - Analysis of each test result
4. **Recommendations** - Specific actions to improve the website
5. **Priority Levels** - Categorize issues as High/Medium/Low priority

Be specific, actionable, and professional. Focus on business impact and practical solutions."""

        # Prepare tool results for LLM
        results_text = json.dumps(tool_results, indent=2)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"User Request: {user_request}\n\nDiagnostic Results:\n{results_text}\n\nPlease analyze these results and provide a comprehensive report."}
        ]
        
        response = self._call_llm(messages)
        
        if not response:
            return "Failed to generate analysis report"
        
        if self.llm_provider == 'openai':
            return response.choices[0].message.content
        elif self.llm_provider == 'anthropic':
            return ''.join([block.text for block in response.content if block.type == 'text'])
    
    def save_report(self, report, url, user_request):
        """Save the analysis report to a file"""
        if not Config.SAVE_REPORTS:
            return
        
        reports_dir = Path(Config.REPORTS_DIR)
        reports_dir.mkdir(exist_ok=True)
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        domain = url.replace('https://', '').replace('http://', '').replace('/', '_')
        filename = f"web_analysis_{domain}_{timestamp}.md"
        
        report_path = reports_dir / filename
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(f"# Web Analysis Report\n\n")
            f.write(f"**URL:** {url}\n")
            f.write(f"**Request:** {user_request}\n")
            f.write(f"**Generated:** {datetime.now().isoformat()}\n\n")
            f.write("---\n\n")
            f.write(report)
        
        self.console.print(f"[green]Report saved to: {report_path}[/green]")
    
    def display_results(self, tool_results):
        """Display diagnostic results in a formatted way"""
        for result_item in tool_results:
            tool_name = result_item.get('tool', 'Unknown')
            result = result_item.get('result', {})
            
            if 'error' in result:
                self.console.print(f"[red]{tool_name.title()}: {result['error']}[/red]")
                continue
            
            # Create a formatted display for each tool
            panel_title = f"{tool_name.replace('_', ' ').title()}"
            
            if tool_name == 'measure_page_speed':
                content = f"Load Time: {result.get('load_time_ms', 'N/A')}ms\n"
                content += f"Performance: {result.get('performance_rating', 'N/A')}\n"
                content += f"Response Size: {result.get('response_size_kb', 'N/A')} KB"
                
            elif tool_name == 'check_ssl_certificate':
                content = f"Status: {result.get('status', 'N/A')}\n"
                content += f"Expires: {result.get('expiry_date', 'N/A')}\n"
                content += f"Days until expiry: {result.get('days_until_expiry', 'N/A')}"
                
            elif tool_name == 'analyze_seo_basics':
                content = f"SEO Score: {result.get('seo_score', 'N/A')}/100\n"
                content += f"Title: {result.get('title', 'Missing')[:50]}...\n"
                content += f"Issues: {len(result.get('seo_issues', []))}"
                
            else:
                # Generic display for other tools
                content = ""
                for key, value in result.items():
                    if key not in ['url', 'all_headers'] and not key.startswith('_'):
                        content += f"{key.replace('_', ' ').title()}: {value}\n"
            
            self.console.print(Panel(content.strip(), title=panel_title))
    
    def run_interactive_mode(self):
        """Run the analyzer in interactive mode"""
        self.console.print(Panel.fit(
            "[bold blue]Web Analyzer[/bold blue]\n"
            "Enter your web diagnostic requests. Type 'quit' to exit.\n"
            "Examples:\n"
            "- Check the speed of https://example.com\n"
            "- Analyze https://mysite.com for SEO issues\n"
            "- Run complete health check on https://website.com",
            title="Welcome"
        ))
        
        while True:
            try:
                user_input = input(f"{Fore.CYAN}webanalyzer> {Style.RESET_ALL}")
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    break
                
                if not user_input.strip():
                    continue
                
                self.process_request(user_input)
                
            except KeyboardInterrupt:
                break
            except EOFError:
                break
        
        self.console.print("[green]Goodbye![/green]")
    
    def process_request(self, user_request, url=None):
        """Process a single user request"""
        self.console.print(f"[yellow]Processing request: {user_request}[/yellow]")
        
        # Analyze request with LLM
        response, error = self.analyze_request(user_request, url)
        if error:
            self.console.print(f"[red]Error: {error}[/red]")
            return
        
        # Execute diagnostic tools
        tool_results = self.process_llm_response(response)
        
        if not tool_results:
            self.console.print("[yellow]No diagnostic tools were executed.[/yellow]")
            return
        
        # Display results
        self.display_results(tool_results)
        
        # Generate and display comprehensive analysis
        self.console.print("\n[bold]Generating comprehensive analysis...[/bold]")
        analysis_report = self.generate_analysis_report(user_request, tool_results)
        
        if analysis_report and analysis_report != "Failed to generate analysis report":
            self.console.print(Panel(analysis_report, title="Analysis Report"))
        else:
            self.console.print("[yellow]Analysis report generation timed out, but diagnostic results are available above.[/yellow]")
        
        # Save report if enabled
        if tool_results and 'result' in tool_results[0]:
            result_url = tool_results[0]['result'].get('url')
            if result_url and analysis_report and analysis_report != "Failed to generate analysis report":
                self.save_report(analysis_report, result_url, user_request)

def main():
    parser = argparse.ArgumentParser(description='Web Analyzer - LLM-powered website diagnostics')
    parser.add_argument('--url', '-u', help='URL to analyze')
    parser.add_argument('--request', '-r', help='Diagnostic request description')
    parser.add_argument('--interactive', '-i', action='store_true', help='Run in interactive mode')
    parser.add_argument('--config-check', action='store_true', help='Check configuration and exit')
    
    args = parser.parse_args()
    
    analyzer = WebAnalyzer()
    
    if args.config_check:
        analyzer.console.print("[green]Configuration is valid![/green]")
        return
    
    if args.interactive or (not args.url and not args.request):
        analyzer.run_interactive_mode()
    else:
        request = args.request or f"Analyze the website {args.url}"
        analyzer.process_request(request, args.url)

if __name__ == "__main__":
    main()