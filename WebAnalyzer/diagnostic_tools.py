import requests
import ssl
import socket
import time
from urllib.parse import urljoin, urlparse
from datetime import datetime, timezone
import json
import re
from bs4 import BeautifulSoup
from cryptography import x509
from cryptography.hazmat.backends import default_backend
import validators


class WebDiagnosticTools:
    def __init__(self, timeout=30):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })

    def measure_page_speed(self, url):
        """Measure page loading speed and basic performance metrics"""
        try:
            if not validators.url(url):
                return {"error": "Invalid URL provided"}
            
            start_time = time.time()
            response = self.session.get(url, timeout=self.timeout)
            end_time = time.time()
            
            load_time = round((end_time - start_time) * 1000, 2)  # Convert to milliseconds
            
            result = {
                "url": url,
                "load_time_ms": load_time,
                "status_code": response.status_code,
                "response_size_bytes": len(response.content),
                "response_size_kb": round(len(response.content) / 1024, 2),
                "performance_rating": self._get_performance_rating(load_time)
            }
            
            return result
            
        except requests.exceptions.RequestException as e:
            return {"error": f"Failed to measure page speed: {str(e)}"}

    def check_ssl_certificate(self, url):
        """Check SSL certificate validity and expiration"""
        try:
            if not validators.url(url):
                return {"error": "Invalid URL provided"}
            
            parsed_url = urlparse(url)
            hostname = parsed_url.hostname
            port = parsed_url.port or 443
            
            if parsed_url.scheme != 'https':
                return {"error": "URL must use HTTPS to check SSL certificate"}
            
            # Get certificate
            context = ssl.create_default_context()
            with socket.create_connection((hostname, port), timeout=self.timeout) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert_der = ssock.getpeercert_chain()[0]
            
            cert = x509.load_der_x509_certificate(cert_der, default_backend())
            
            # Parse certificate information
            not_before = cert.not_valid_before
            not_after = cert.not_valid_after
            current_time = datetime.now(timezone.utc)
            
            days_until_expiry = (not_after - current_time).days
            
            result = {
                "url": url,
                "valid": current_time >= not_before and current_time <= not_after,
                "issued_date": not_before.isoformat(),
                "expiry_date": not_after.isoformat(),
                "days_until_expiry": days_until_expiry,
                "issuer": cert.issuer.rfc4514_string(),
                "subject": cert.subject.rfc4514_string(),
                "status": "valid" if days_until_expiry > 0 else "expired"
            }
            
            if days_until_expiry <= 30:
                result["warning"] = f"Certificate expires in {days_until_expiry} days"
                
            return result
            
        except Exception as e:
            return {"error": f"Failed to check SSL certificate: {str(e)}"}

    def validate_html(self, url):
        """Basic HTML structure validation and CSS analysis"""
        try:
            if not validators.url(url):
                return {"error": "Invalid URL provided"}
            
            response = self.session.get(url, timeout=self.timeout)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Basic HTML structure checks
            result = {
                "url": url,
                "has_doctype": bool(response.text.strip().lower().startswith('<!doctype')),
                "has_title": bool(soup.find('title')),
                "title_length": len(soup.find('title').get_text()) if soup.find('title') else 0,
                "has_meta_description": bool(soup.find('meta', attrs={'name': 'description'})),
                "has_meta_viewport": bool(soup.find('meta', attrs={'name': 'viewport'})),
                "h1_count": len(soup.find_all('h1')),
                "img_without_alt": len([img for img in soup.find_all('img') if not img.get('alt')]),
                "total_images": len(soup.find_all('img')),
                "external_links": len([a for a in soup.find_all('a', href=True) if self._is_external_link(a['href'], url)]),
                "internal_links": len([a for a in soup.find_all('a', href=True) if not self._is_external_link(a['href'], url)]),
                "css_files": len(soup.find_all('link', rel='stylesheet')),
                "js_files": len(soup.find_all('script', src=True))
            }
            
            # Validation warnings
            warnings = []
            if not result["has_doctype"]:
                warnings.append("Missing DOCTYPE declaration")
            if not result["has_title"]:
                warnings.append("Missing title tag")
            if result["title_length"] > 60:
                warnings.append("Title tag is too long (>60 characters)")
            if not result["has_meta_description"]:
                warnings.append("Missing meta description")
            if not result["has_meta_viewport"]:
                warnings.append("Missing viewport meta tag")
            if result["h1_count"] != 1:
                warnings.append(f"Should have exactly 1 H1 tag, found {result['h1_count']}")
            if result["img_without_alt"] > 0:
                warnings.append(f"{result['img_without_alt']} images missing alt attributes")
                
            result["warnings"] = warnings
            result["validation_score"] = max(0, 100 - len(warnings) * 10)
            
            return result
            
        except requests.exceptions.RequestException as e:
            return {"error": f"Failed to validate HTML: {str(e)}"}

    def check_response_headers(self, url):
        """Analyze HTTP response headers and status codes"""
        try:
            if not validators.url(url):
                return {"error": "Invalid URL provided"}
            
            response = self.session.get(url, timeout=self.timeout)
            
            headers = dict(response.headers)
            
            # Security headers analysis
            security_headers = {
                "Content-Security-Policy": headers.get("Content-Security-Policy"),
                "X-Frame-Options": headers.get("X-Frame-Options"),
                "X-Content-Type-Options": headers.get("X-Content-Type-Options"),
                "Strict-Transport-Security": headers.get("Strict-Transport-Security"),
                "X-XSS-Protection": headers.get("X-XSS-Protection"),
                "Referrer-Policy": headers.get("Referrer-Policy")
            }
            
            missing_security_headers = [k for k, v in security_headers.items() if v is None]
            
            result = {
                "url": url,
                "status_code": response.status_code,
                "status_text": response.reason,
                "content_type": headers.get("Content-Type"),
                "content_length": headers.get("Content-Length"),
                "server": headers.get("Server"),
                "cache_control": headers.get("Cache-Control"),
                "security_headers": security_headers,
                "missing_security_headers": missing_security_headers,
                "all_headers": headers,
                "security_score": max(0, 100 - len(missing_security_headers) * 15)
            }
            
            return result
            
        except requests.exceptions.RequestException as e:
            return {"error": f"Failed to check response headers: {str(e)}"}

    def analyze_seo_basics(self, url):
        """Analyze basic SEO elements and metrics"""
        try:
            if not validators.url(url):
                return {"error": "Invalid URL provided"}
            
            response = self.session.get(url, timeout=self.timeout)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            title = soup.find('title')
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            h1_tags = soup.find_all('h1')
            h2_tags = soup.find_all('h2')
            
            # Text content analysis
            text_content = soup.get_text()
            word_count = len(text_content.split())
            
            result = {
                "url": url,
                "title": title.get_text() if title else None,
                "title_length": len(title.get_text()) if title else 0,
                "meta_description": meta_desc.get('content') if meta_desc else None,
                "meta_description_length": len(meta_desc.get('content')) if meta_desc else 0,
                "h1_count": len(h1_tags),
                "h1_text": [h1.get_text().strip() for h1 in h1_tags],
                "h2_count": len(h2_tags),
                "word_count": word_count,
                "images_total": len(soup.find_all('img')),
                "images_without_alt": len([img for img in soup.find_all('img') if not img.get('alt')]),
                "internal_links": len([a for a in soup.find_all('a', href=True) if not self._is_external_link(a['href'], url)]),
                "external_links": len([a for a in soup.find_all('a', href=True) if self._is_external_link(a['href'], url)])
            }
            
            # SEO score calculation
            score = 100
            issues = []
            
            if not result["title"]:
                score -= 20
                issues.append("Missing title tag")
            elif result["title_length"] < 30 or result["title_length"] > 60:
                score -= 10
                issues.append("Title length should be 30-60 characters")
                
            if not result["meta_description"]:
                score -= 15
                issues.append("Missing meta description")
            elif result["meta_description_length"] < 120 or result["meta_description_length"] > 160:
                score -= 10
                issues.append("Meta description should be 120-160 characters")
                
            if result["h1_count"] != 1:
                score -= 15
                issues.append("Should have exactly one H1 tag")
                
            if result["word_count"] < 300:
                score -= 10
                issues.append("Content seems too short (less than 300 words)")
                
            if result["images_without_alt"] > 0:
                score -= 10
                issues.append(f"{result['images_without_alt']} images missing alt text")
            
            result["seo_score"] = max(0, score)
            result["seo_issues"] = issues
            
            return result
            
        except requests.exceptions.RequestException as e:
            return {"error": f"Failed to analyze SEO: {str(e)}"}

    def check_mobile_friendly(self, url):
        """Basic mobile-friendliness checks"""
        try:
            if not validators.url(url):
                return {"error": "Invalid URL provided"}
            
            response = self.session.get(url, timeout=self.timeout)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            viewport_meta = soup.find('meta', attrs={'name': 'viewport'})
            
            result = {
                "url": url,
                "has_viewport_meta": bool(viewport_meta),
                "viewport_content": viewport_meta.get('content') if viewport_meta else None,
                "responsive_images": len([img for img in soup.find_all('img') if img.get('srcset') or 'responsive' in str(img.get('class', []))]),
                "total_images": len(soup.find_all('img')),
                "has_media_queries": 'media=' in response.text or '@media' in response.text,
                "uses_bootstrap": 'bootstrap' in response.text.lower(),
                "uses_foundation": 'foundation' in response.text.lower()
            }
            
            # Mobile score calculation
            score = 0
            if result["has_viewport_meta"]:
                score += 40
            if result["has_media_queries"]:
                score += 30
            if result["responsive_images"] > 0:
                score += 20
            if result["uses_bootstrap"] or result["uses_foundation"]:
                score += 10
                
            result["mobile_score"] = score
            
            recommendations = []
            if not result["has_viewport_meta"]:
                recommendations.append("Add viewport meta tag")
            if not result["has_media_queries"]:
                recommendations.append("Use CSS media queries for responsive design")
            if result["responsive_images"] == 0 and result["total_images"] > 0:
                recommendations.append("Consider using responsive images")
                
            result["recommendations"] = recommendations
            
            return result
            
        except requests.exceptions.RequestException as e:
            return {"error": f"Failed to check mobile friendliness: {str(e)}"}

    def scan_broken_links(self, url, max_links=50):
        """Scan for broken links on the page"""
        try:
            if not validators.url(url):
                return {"error": "Invalid URL provided"}
            
            response = self.session.get(url, timeout=self.timeout)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            links = soup.find_all('a', href=True)
            
            # Limit the number of links to check
            links = links[:max_links]
            
            broken_links = []
            working_links = []
            total_checked = 0
            
            for link in links:
                href = link['href']
                
                # Convert relative URLs to absolute
                full_url = urljoin(url, href)
                
                # Skip mailto, tel, and fragment links
                if full_url.startswith(('mailto:', 'tel:', '#')):
                    continue
                    
                total_checked += 1
                
                try:
                    # Use HEAD request for faster checking
                    link_response = self.session.head(full_url, timeout=10, allow_redirects=True)
                    
                    if link_response.status_code >= 400:
                        broken_links.append({
                            "url": full_url,
                            "status_code": link_response.status_code,
                            "link_text": link.get_text().strip()[:100]
                        })
                    else:
                        working_links.append({
                            "url": full_url,
                            "status_code": link_response.status_code
                        })
                        
                except requests.exceptions.RequestException as e:
                    broken_links.append({
                        "url": full_url,
                        "error": str(e),
                        "link_text": link.get_text().strip()[:100]
                    })
            
            result = {
                "url": url,
                "total_links_found": len(links),
                "total_links_checked": total_checked,
                "working_links": len(working_links),
                "broken_links_count": len(broken_links),
                "broken_links": broken_links,
                "link_health_score": round((len(working_links) / max(total_checked, 1)) * 100, 1) if total_checked > 0 else 0
            }
            
            return result
            
        except requests.exceptions.RequestException as e:
            return {"error": f"Failed to scan broken links: {str(e)}"}

    def _get_performance_rating(self, load_time_ms):
        """Get performance rating based on load time"""
        if load_time_ms < 1000:
            return "Excellent"
        elif load_time_ms < 2500:
            return "Good"
        elif load_time_ms < 4000:
            return "Fair"
        else:
            return "Poor"

    def _is_external_link(self, href, base_url):
        """Check if a link is external"""
        if href.startswith(('http://', 'https://')):
            return urlparse(href).netloc != urlparse(base_url).netloc
        return False

    def run_comprehensive_analysis(self, url):
        """Run all diagnostic tools and return comprehensive analysis"""
        results = {}
        
        print(f"Running comprehensive analysis for: {url}")
        
        tests = [
            ("page_speed", self.measure_page_speed),
            ("ssl_certificate", self.check_ssl_certificate),
            ("html_validation", self.validate_html),
            ("response_headers", self.check_response_headers),
            ("seo_analysis", self.analyze_seo_basics),
            ("mobile_friendly", self.check_mobile_friendly),
            ("broken_links", self.scan_broken_links)
        ]
        
        for test_name, test_func in tests:
            try:
                print(f"Running {test_name} test...")
                results[test_name] = test_func(url)
            except Exception as e:
                results[test_name] = {"error": f"Test failed: {str(e)}"}
        
        return {
            "url": url,
            "analysis_timestamp": datetime.now().isoformat(),
            "results": results
        }