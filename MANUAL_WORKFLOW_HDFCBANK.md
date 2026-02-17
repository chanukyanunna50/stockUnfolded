# Manual Workflow: Get HDFC Bank Annual Report

## 🎯 Goal
Download the correct HDFC Bank annual report and cache it in the system.

## 📋 Step-by-Step Guide

### Step 1: Visit Report Source

Open **ONE** of these links in your browser:

**Option A: Screener.in** (Recommended) ⭐
```
https://www.screener.in/company/HDFCBANK/consolidated/
```
- Scroll down to find "Annual Reports" section
- Look for FY 2023-24 or latest year
- Click download link

**Option B: Trendlyne**
```
https://trendlyne.com/equity/HDFCBANK/annual-reports/
```
- Click on "Annual Reports" tab
- Download FY 2023-24 report

**Option C: BSE Direct**
```
https://www.bseindia.com/stock-share-price/hdfc-bank-ltd/hdfcbank/500180/
```
- Click "Corp Information" dropdown
- Select "Annual Reports"
- Find FY 2023-24 report

**Option D: Company Website**
```
https://www.hdfcbank.com/personal/resources/learning-centre/invest/annual-reports
```
- Find latest annual report
- Download PDF

---

### Step 2: Download the PDF

**What to look for:**
- ✅ File name: Should contain "Annual Report" or "Integrated Report"
- ✅ Year: FY 2023-24 or FY24 or 2024
- ✅ Size: Should be 5-50 MB (large file)
- ❌ Avoid: "Quarterly", "Update", "Compliance", "Notice"

**Example correct file names:**
- `HDFC_Bank_Annual_Report_FY24.pdf`
- `Integrated_Annual_Report_2023-24.pdf`
- `HDFC-AR-2024.pdf`

---

### Step 3: Verify and Cache

Once downloaded, run the validation script:

**Interactive Mode (Easiest):**
```bash
cd /Users/chanukyanunna/projects/StockUnfolded
python3 add_report_manually.py
```

Then enter:
```
Enter PDF path: ~/Downloads/HDFC_Bank_Annual_Report.pdf
Enter stock symbol: HDFCBANK
Enter year: 2024
```

**Command Line Mode:**
```bash
python3 add_report_manually.py ~/Downloads/HDFC_Bank_Annual_Report.pdf HDFCBANK 2024
```

---

### Step 4: What the Script Does

The script will:
1. ✅ Check if file exists
2. ✅ Verify it's a valid PDF
3. ✅ Check file size (should be > 1 MB)
4. ✅ Extract text from first page
5. ✅ Count pages (should be 100+)
6. ✅ Look for keywords: "annual report", "integrated report"
7. ⚠️ Warn about: "secretarial compliance", "quarterly"
8. 📝 Show you preview of first 300 characters
9. ❓ Ask for confirmation
10. 💾 Copy to cache if confirmed

**Output Example:**
```
================================================================================
Validating Annual Report: HDFCBANK - 2024
================================================================================

📄 File: HDFC_Bank_Annual_Report.pdf
   Size: 15.45 MB
   ✅ Valid PDF file

🔍 Analyzing PDF content...
   ✅ Successfully extracted text
   Pages: 234

📊 Content Analysis:
   ✅ Contains 'annual report': True
   ✅ Contains 'integrated report': True
   ✅ Contains 'financial year': True

📝 First 300 characters:
   ----------------------------------------------------------------------------
   HDFC Bank Limited
   Integrated Annual Report 2023-24

   Building on our legacy of trust and innovation...
   ----------------------------------------------------------------------------

❓ Does this look like the correct annual report?
   Proceed with caching? (y/n): y

💾 Caching report...
   ✅ Cached to: cache/reports/HDFCBANK/annual_report_2024.pdf

🎉 SUCCESS!
   Report is now cached and ready for analysis
```

---

## 🎯 After Caching

Once cached, you can:

**1. Analyze with existing PDF processor:**
```python
from pdf_processor import AnnualReportProcessor

processor = AnnualReportProcessor()
report_path = "cache/reports/HDFCBANK/annual_report_2024.pdf"

# Extract MD&A section
md_section = processor.find_md_section(report_path)

# Extract key metrics
metrics = processor.extract_key_metrics(md_section)
```

**2. Use in Radar List:**
- Add HDFCBANK to watchlist
- Click "Analyze Report"
- LLM will analyze the cached PDF
- Ask custom questions

**3. Future queries:**
- Report is cached forever
- Instant access (0.00s)
- No re-download needed

---

## 🐛 Troubleshooting

### Issue 1: "File not found"
```
Solution: Check the path. Use absolute path or drag file into terminal.
Example: ~/Downloads/report.pdf or /Users/you/Downloads/report.pdf
```

### Issue 2: "Could not extract text"
```
Solution: PDF might be scanned images, not text.
Try: Use a different source or OCR the PDF first.
```

### Issue 3: "Very few pages"
```
Solution: You might have downloaded a summary or update.
Go back to source and find the full annual report (100+ pages).
```

### Issue 4: Script says "secretarial compliance"
```
Solution: Wrong document! That's a compliance filing, not annual report.
Look for links that specifically say "Annual Report" or "Integrated Report".
```

---

## 💡 Tips

1. **Screener.in is easiest** - Has direct BSE links
2. **File size matters** - Annual reports are 5-50 MB, not 1 MB
3. **Check first page** - Should clearly say "Annual Report"
4. **Cache once, use forever** - No need to re-download
5. **When in doubt** - Show me the first page and I'll verify

---

## ⏱️ Time Estimate

- Find link: **1 minute**
- Download: **30 seconds**
- Verify & cache: **1 minute**

**Total: ~2.5 minutes**

Once done, instant access forever! ⚡

---

## 🚀 Ready?

Try it now with HDFC Bank:

1. Open: https://www.screener.in/company/HDFCBANK/consolidated/
2. Download the annual report
3. Run: `python3 add_report_manually.py`
4. Enter the download path
5. Confirm when prompted

Let me know once you've downloaded it and I'll help verify! 👍
