#!/usr/bin/env python3
"""
Manual Report Upload Helper
Verifies and caches annual reports
"""

import sys
import shutil
from pathlib import Path
from pdf_processor import AnnualReportProcessor
import pdfplumber

def validate_and_cache_report(pdf_path: str, symbol: str, year: int):
    """
    Validate that PDF is an annual report and cache it

    Args:
        pdf_path: Path to downloaded PDF
        symbol: Stock symbol (e.g., "HDFCBANK")
        year: Report year (e.g., 2024)
    """

    pdf_path = Path(pdf_path)

    print("=" * 80)
    print(f"Validating Annual Report: {symbol} - {year}")
    print("=" * 80)

    # Check if file exists
    if not pdf_path.exists():
        print(f"\n❌ File not found: {pdf_path}")
        print("Please check the path and try again.")
        return False

    print(f"\n📄 File: {pdf_path.name}")
    print(f"   Size: {pdf_path.stat().st_size / (1024*1024):.2f} MB")

    # Validate it's a PDF
    if not pdf_path.suffix.lower() == '.pdf':
        print(f"❌ Not a PDF file")
        return False

    print(f"   ✅ Valid PDF file")

    # Check file size (should be > 1 MB for annual reports)
    size_mb = pdf_path.stat().st_size / (1024 * 1024)
    if size_mb < 1:
        print(f"⚠️  File is very small ({size_mb:.2f} MB)")
        print("   Annual reports are usually 5-50 MB")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            return False

    # Try to extract text and verify
    print(f"\n🔍 Analyzing PDF content...")

    try:
        processor = AnnualReportProcessor()

        # Extract first page
        text = processor.extract_text(str(pdf_path), max_pages=1)

        if not text:
            print(f"❌ Could not extract text from PDF")
            return False

        print(f"   ✅ Successfully extracted text")

        # Check page count
        with pdfplumber.open(pdf_path) as pdf:
            page_count = len(pdf.pages)

        print(f"   Pages: {page_count}")

        if page_count < 20:
            print(f"   ⚠️  Very few pages ({page_count})")
            print(f"   Annual reports typically have 100+ pages")

        # Check for key indicators
        text_lower = text.lower()

        indicators = {
            "annual report": "annual report" in text_lower,
            "integrated report": "integrated report" in text_lower,
            "financial year": "financial year" in text_lower or f"fy{year}" in text_lower or f"fy {year}" in text_lower,
        }

        bad_indicators = {
            "secretarial compliance": "secretarial compliance" in text_lower,
            "quarterly": "quarterly" in text_lower and "annual" not in text_lower,
        }

        print(f"\n📊 Content Analysis:")
        for key, value in indicators.items():
            status = "✅" if value else "❌"
            print(f"   {status} Contains '{key}': {value}")

        for key, value in bad_indicators.items():
            if value:
                print(f"   ⚠️  WARNING: Contains '{key}': {value}")

        # Show preview
        print(f"\n📝 First 300 characters:")
        print("   " + "-" * 76)
        preview = text[:300].replace('\n', '\n   ')
        print(f"   {preview}")
        print("   " + "-" * 76)

        # Ask for confirmation
        print(f"\n❓ Does this look like the correct annual report?")
        response = input("   Proceed with caching? (y/n): ")

        if response.lower() != 'y':
            print("❌ Cancelled")
            return False

        # Cache the report
        print(f"\n💾 Caching report...")

        cache_dir = Path("cache/reports") / symbol.upper()
        cache_dir.mkdir(parents=True, exist_ok=True)

        cache_path = cache_dir / f"annual_report_{year}.pdf"

        # Copy to cache
        shutil.copy2(pdf_path, cache_path)

        print(f"   ✅ Cached to: {cache_path}")
        print(f"\n🎉 SUCCESS!")
        print(f"   Report is now cached and ready for analysis")

        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("Manual Report Upload Helper")
    print("=" * 80)

    if len(sys.argv) < 4:
        print("\nUsage:")
        print("  python3 add_report_manually.py <pdf_path> <symbol> <year>")
        print("\nExample:")
        print('  python3 add_report_manually.py ~/Downloads/HDFC_AR_2024.pdf HDFCBANK 2024')
        print()

        # Interactive mode
        print("Interactive Mode")
        print("-" * 80)

        pdf_path = input("Enter PDF path: ").strip()
        symbol = input("Enter stock symbol (e.g., HDFCBANK): ").strip().upper()
        year = input("Enter year (e.g., 2024): ").strip()

        try:
            year = int(year)
        except:
            print("❌ Invalid year")
            sys.exit(1)

        validate_and_cache_report(pdf_path, symbol, year)
    else:
        pdf_path = sys.argv[1]
        symbol = sys.argv[2].upper()
        year = int(sys.argv[3])

        validate_and_cache_report(pdf_path, symbol, year)
