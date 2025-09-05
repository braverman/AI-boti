import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # LLM API Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
    
    # Default LLM provider - can be 'openai' or 'anthropic'
    DEFAULT_LLM_PROVIDER = os.getenv('DEFAULT_LLM_PROVIDER', 'openai')
    
    # OpenAI Configuration
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4')
    OPENAI_MAX_TOKENS = int(os.getenv('OPENAI_MAX_TOKENS', '2000'))
    OPENAI_TEMPERATURE = float(os.getenv('OPENAI_TEMPERATURE', '0.7'))
    
    # Anthropic Configuration  
    ANTHROPIC_MODEL = os.getenv('ANTHROPIC_MODEL', 'claude-3-sonnet-20240229')
    ANTHROPIC_MAX_TOKENS = int(os.getenv('ANTHROPIC_MAX_TOKENS', '2000'))
    ANTHROPIC_TEMPERATURE = float(os.getenv('ANTHROPIC_TEMPERATURE', '0.7'))
    
    # Web Diagnostic Configuration
    REQUEST_TIMEOUT = int(os.getenv('REQUEST_TIMEOUT', '30'))
    MAX_LINKS_TO_CHECK = int(os.getenv('MAX_LINKS_TO_CHECK', '50'))
    USER_AGENT = os.getenv('USER_AGENT', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
    
    # Output Configuration
    VERBOSE_OUTPUT = os.getenv('VERBOSE_OUTPUT', 'false').lower() == 'true'
    SAVE_REPORTS = os.getenv('SAVE_REPORTS', 'true').lower() == 'true'
    REPORTS_DIR = os.getenv('REPORTS_DIR', 'reports')
    
    @classmethod
    def validate_config(cls):
        """Validate that required configuration is present"""
        errors = []
        
        if not cls.OPENAI_API_KEY and not cls.ANTHROPIC_API_KEY:
            errors.append("Either OPENAI_API_KEY or ANTHROPIC_API_KEY must be set")
            
        if cls.DEFAULT_LLM_PROVIDER not in ['openai', 'anthropic']:
            errors.append("DEFAULT_LLM_PROVIDER must be either 'openai' or 'anthropic'")
            
        if cls.DEFAULT_LLM_PROVIDER == 'openai' and not cls.OPENAI_API_KEY:
            errors.append("OPENAI_API_KEY is required when using OpenAI as default provider")
            
        if cls.DEFAULT_LLM_PROVIDER == 'anthropic' and not cls.ANTHROPIC_API_KEY:
            errors.append("ANTHROPIC_API_KEY is required when using Anthropic as default provider")
            
        return errors
    
    @classmethod
    def get_llm_config(cls, provider=None):
        """Get LLM configuration for the specified provider"""
        provider = provider or cls.DEFAULT_LLM_PROVIDER
        
        if provider == 'openai':
            return {
                'api_key': cls.OPENAI_API_KEY,
                'model': cls.OPENAI_MODEL,
                'max_tokens': cls.OPENAI_MAX_TOKENS,
                'temperature': cls.OPENAI_TEMPERATURE
            }
        elif provider == 'anthropic':
            return {
                'api_key': cls.ANTHROPIC_API_KEY,
                'model': cls.ANTHROPIC_MODEL,
                'max_tokens': cls.ANTHROPIC_MAX_TOKENS,
                'temperature': cls.ANTHROPIC_TEMPERATURE
            }
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")

# Available diagnostic functions for LLM tool calling
AVAILABLE_TOOLS = [
    {
        "name": "measure_page_speed",
        "description": "Measure page loading speed and performance metrics for a given URL",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The URL to analyze for page speed"
                }
            },
            "required": ["url"]
        }
    },
    {
        "name": "check_ssl_certificate", 
        "description": "Check SSL certificate validity, expiration date, and security details",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The HTTPS URL to check SSL certificate for"
                }
            },
            "required": ["url"]
        }
    },
    {
        "name": "validate_html",
        "description": "Validate HTML structure, check for missing elements, and analyze basic markup quality",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string", 
                    "description": "The URL to validate HTML structure for"
                }
            },
            "required": ["url"]
        }
    },
    {
        "name": "check_response_headers",
        "description": "Analyze HTTP response headers including security headers and caching directives",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The URL to analyze HTTP headers for"
                }
            },
            "required": ["url"]
        }
    },
    {
        "name": "analyze_seo_basics",
        "description": "Analyze basic SEO elements like title tags, meta descriptions, heading structure, and content",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The URL to analyze for SEO optimization"
                }
            },
            "required": ["url"]
        }
    },
    {
        "name": "check_mobile_friendly", 
        "description": "Check mobile-friendliness including viewport settings and responsive design elements",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The URL to check for mobile compatibility"
                }
            },
            "required": ["url"]
        }
    },
    {
        "name": "scan_broken_links",
        "description": "Scan the page for broken links and analyze link health",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The URL to scan for broken links"
                },
                "max_links": {
                    "type": "integer",
                    "description": "Maximum number of links to check (default: 50)",
                    "default": 50
                }
            },
            "required": ["url"]
        }
    },
    {
        "name": "run_comprehensive_analysis",
        "description": "Run all available diagnostic tests on the website for a complete health check",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The URL to perform comprehensive analysis on"
                }
            },
            "required": ["url"]
        }
    }
]