"""
Report Fetcher - Download and cache annual reports
Hybrid approach: Web search + NSE API + Caching
"""

import os
import requests
import logging
from pathlib import Path
from typing import Optional, Dict
import time
from urllib.parse import quote_plus

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ReportFetcher:
    """Fetch annual reports using hybrid approach"""

    def __init__(self, cache_dir: str = "cache/reports"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        self.nse_session = None
        self._init_nse_session()

    def _init_nse_session(self):
        """Initialize NSE session with cookies"""
        self.nse_session = requests.Session()
        self.nse_headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'application/json',
            'Accept-Language': 'en-US,en;q=0.9',
            'Referer': 'https://www.nseindia.com/'
        }

        # Get cookies
        try:
            self.nse_session.get(
                "https://www.nseindia.com",
                headers=self.nse_headers,
                timeout=10
            )
            time.sleep(1)
        except Exception as e:
            logger.warning(f"NSE session init failed: {e}")

    def get_cache_path(self, symbol: str, year: int) -> Path:
        """Get cache file path for report"""
        symbol_dir = self.cache_dir / symbol.upper()
        symbol_dir.mkdir(exist_ok=True)
        return symbol_dir / f"annual_report_{year}.pdf"

    def cached_report_exists(self, symbol: str, year: int) -> bool:
        """Check if report is already cached"""
        cache_path = self.get_cache_path(symbol, year)

        if cache_path.exists():
            # Check file size (should be > 100KB)
            if cache_path.stat().st_size > 100 * 1024:
                logger.info(f"✅ Found cached report: {cache_path}")
                return True
            else:
                logger.warning(f"Cached file too small, will re-download")
                cache_path.unlink()

        return False

    def get_company_info(self, symbol: str) -> Optional[Dict]:
        """Get company info from NSE API"""
        try:
            url = f"https://www.nseindia.com/api/quote-equity?symbol={symbol}"

            response = self.nse_session.get(
                url,
                headers=self.nse_headers,
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                company_name = data.get('info', {}).get('companyName', symbol)
                logger.info(f"✅ NSE: Found company - {company_name}")

                return {
                    'name': company_name,
                    'symbol': symbol,
                    'sector': data.get('info', {}).get('industry', ''),
                    'isin': data.get('info', {}).get('isin', '')
                }
            else:
                logger.warning(f"NSE API returned {response.status_code}")

        except Exception as e:
            logger.warning(f"NSE API error: {e}")

        return {'name': symbol, 'symbol': symbol}

    def search_web_for_report(self, company_name: str, year: int) -> Optional[str]:
        """
        Search web for annual report PDF
        Uses DuckDuckGo (no API key needed)
        """
        try:
            # Clean company name for search
            clean_name = company_name.replace('Limited', '').replace('Ltd', '').strip()

            # Build search query
            search_query = f"{clean_name} annual report {year} filetype:pdf"
            logger.info(f"🔍 Searching: {search_query}")

            # Use DuckDuckGo HTML search (no API needed)
            search_url = f"https://html.duckduckgo.com/html/?q={quote_plus(search_query)}"

            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }

            response = requests.get(search_url, headers=headers, timeout=15)

            if response.status_code == 200:
                # Parse HTML to find PDF links
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(response.text, 'html.parser')

                # Look for links
                links = soup.find_all('a', href=True)

                for link in links:
                    href = link.get('href', '')

                    # DuckDuckGo wraps URLs
                    if 'uddg=' in href:
                        # Extract actual URL
                        import urllib.parse
                        parsed = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
                        if 'uddg' in parsed:
                            actual_url = parsed['uddg'][0]

                            # Check if it's a PDF
                            if '.pdf' in actual_url.lower():
                                # Verify it's from a reliable source
                                reliable_sources = [
                                    'bseindia.com',
                                    'nseindia.com',
                                    company_name.split()[0].lower() + '.com',
                                    'moneycontrol.com',
                                    'screener.in'
                                ]

                                if any(source in actual_url.lower() for source in reliable_sources):
                                    logger.info(f"✅ Found PDF: {actual_url[:80]}...")
                                    return actual_url

                logger.warning("No suitable PDF found in search results")

        except Exception as e:
            logger.error(f"Web search error: {e}")

        return None

    def download_pdf(self, url: str, save_path: Path) -> bool:
        """Download PDF from URL"""
        try:
            logger.info(f"📥 Downloading from: {url[:80]}...")

            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }

            response = requests.get(url, headers=headers, stream=True, timeout=30)

            if response.status_code == 200:
                # Check content type
                content_type = response.headers.get('Content-Type', '')
                if 'pdf' not in content_type.lower():
                    logger.warning(f"Response is not PDF: {content_type}")
                    return False

                # Download in chunks
                with open(save_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)

                # Verify file size
                file_size = save_path.stat().st_size
                size_mb = file_size / (1024 * 1024)

                if file_size > 100 * 1024:  # > 100KB
                    logger.info(f"✅ Downloaded successfully: {size_mb:.2f} MB")
                    return True
                else:
                    logger.error("Downloaded file too small")
                    save_path.unlink()
                    return False

            else:
                logger.error(f"Download failed: {response.status_code}")
                return False

        except Exception as e:
            logger.error(f"Download error: {e}")
            if save_path.exists():
                save_path.unlink()
            return False

    def get_annual_report(self, symbol: str, year: int = 2024) -> Optional[Path]:
        """
        Get annual report for a company

        Returns:
            Path to downloaded PDF or None if not found
        """
        logger.info(f"\n{'='*80}")
        logger.info(f"Fetching Annual Report: {symbol} - {year}")
        logger.info(f"{'='*80}\n")

        # Step 1: Check cache
        logger.info("1️⃣ Checking cache...")
        if self.cached_report_exists(symbol, year):
            cache_path = self.get_cache_path(symbol, year)
            logger.info(f"✅ Using cached report: {cache_path}")
            return cache_path

        logger.info("⚠️  No cached report found\n")

        # Step 2: Get company info from NSE
        logger.info("2️⃣ Getting company info from NSE...")
        company_info = self.get_company_info(symbol)

        if not company_info:
            logger.error("❌ Could not get company info")
            return None

        logger.info(f"   Company: {company_info['name']}\n")

        # Step 3: Search web for report
        logger.info("3️⃣ Searching web for annual report...")
        pdf_url = self.search_web_for_report(company_info['name'], year)

        if not pdf_url:
            logger.error("❌ Could not find report via web search")
            logger.info("💡 Manual upload option required")
            return None

        # Step 4: Download and cache
        logger.info("\n4️⃣ Downloading PDF...")
        cache_path = self.get_cache_path(symbol, year)

        if self.download_pdf(pdf_url, cache_path):
            logger.info(f"\n{'='*80}")
            logger.info(f"🎉 SUCCESS!")
            logger.info(f"Report saved: {cache_path}")
            logger.info(f"{'='*80}\n")
            return cache_path

        logger.error("❌ Download failed")
        return None


# Convenience function
def get_report(symbol: str, year: int = 2024) -> Optional[Path]:
    """Quick function to get annual report"""
    fetcher = ReportFetcher()
    return fetcher.get_annual_report(symbol, year)


if __name__ == "__main__":
    # Test with DCB Bank
    report = get_report("DCBBANK", 2024)

    if report:
        print(f"\n✅ Report downloaded: {report}")
        print(f"   Size: {report.stat().st_size / (1024*1024):.2f} MB")
    else:
        print("\n❌ Could not download report")
