#!/usr/bin/env python3
"""
Easy Query Viewer - Multiple Output Formats
Usage:
    python3 view_queries.py              # View in terminal
    python3 view_queries.py --csv        # Export to CSV
    python3 view_queries.py --excel      # Export to Excel
    python3 view_queries.py --html       # Export to HTML
"""

import sqlite3
import json
import sys
from datetime import datetime
from pathlib import Path

DB_PATH = 'cache/query_logs.db'


def get_queries(limit=50):
    """Get queries from database"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            timestamp,
            user_query,
            groq_response,
            database_filters,
            results_count,
            execution_time_ms,
            error_message
        FROM query_logs
        ORDER BY timestamp DESC
        LIMIT ?
    """, (limit,))

    queries = cursor.fetchall()
    conn.close()
    return queries


def format_criteria(groq_response):
    """Extract and format criteria from Groq response"""
    if not groq_response:
        return ""

    try:
        data = json.loads(groq_response)
        if 'criteria' in data:
            criteria = []
            for key, value in data['criteria'].items():
                if value is not None:
                    criteria.append(f"{key}={value}")
            return ", ".join(criteria)
    except:
        pass
    return ""


def view_terminal():
    """Display queries in terminal"""
    queries = get_queries()

    print("\n" + "="*100)
    print("📝 QUERY LOGS")
    print("="*100)

    for query in queries:
        id, timestamp, user_query, groq_response, db_filters, count, exec_time, error = query

        dt = datetime.fromisoformat(timestamp)
        time_str = dt.strftime('%b %d, %Y %I:%M %p')

        print(f"\n#{id} | {time_str} | {count} results | {exec_time:.1f}ms")
        print("-"*100)
        print(f"Query: {user_query[:100]}..." if len(user_query) > 100 else f"Query: {user_query}")

        criteria = format_criteria(groq_response)
        if criteria:
            print(f"Criteria: {criteria[:100]}..." if len(criteria) > 100 else f"Criteria: {criteria}")

        if error:
            print(f"❌ Error: {error}")

        print("="*100)


def export_csv():
    """Export to CSV"""
    import csv

    queries = get_queries(limit=1000)
    output_file = 'query_logs_export.csv'

    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['ID', 'Timestamp', 'User Query', 'Criteria', 'Results Count',
                        'Execution Time (ms)', 'Error'])

        for query in queries:
            id, timestamp, user_query, groq_response, db_filters, count, exec_time, error = query
            criteria = format_criteria(groq_response)

            writer.writerow([
                id,
                timestamp,
                user_query,
                criteria,
                count,
                f"{exec_time:.2f}",
                error or ""
            ])

    print(f"✅ Exported to {output_file}")
    return output_file


def export_excel():
    """Export to Excel"""
    try:
        import pandas as pd
    except ImportError:
        print("❌ pandas not installed. Run: pip install pandas openpyxl")
        return

    queries = get_queries(limit=1000)

    data = []
    for query in queries:
        id, timestamp, user_query, groq_response, db_filters, count, exec_time, error = query

        dt = datetime.fromisoformat(timestamp)
        criteria = format_criteria(groq_response)

        data.append({
            'ID': id,
            'Date': dt.strftime('%Y-%m-%d'),
            'Time': dt.strftime('%H:%M:%S'),
            'User Query': user_query,
            'Criteria': criteria,
            'Results': count,
            'Exec Time (ms)': round(exec_time, 2),
            'Error': error or ""
        })

    df = pd.DataFrame(data)
    output_file = 'query_logs_export.xlsx'
    df.to_excel(output_file, index=False, engine='openpyxl')

    print(f"✅ Exported to {output_file}")
    return output_file


def export_html():
    """Export to HTML"""
    queries = get_queries(limit=1000)

    html = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Query Logs</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
        h1 { color: #333; }
        .query { background: white; padding: 15px; margin: 10px 0; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .query-header { display: flex; justify-content: space-between; margin-bottom: 10px; }
        .query-id { font-weight: bold; color: #2196F3; }
        .query-time { color: #666; }
        .query-text { margin: 10px 0; padding: 10px; background: #f9f9f9; border-left: 3px solid #2196F3; }
        .query-criteria { color: #666; font-size: 0.9em; margin: 5px 0; }
        .query-results { display: inline-block; background: #4CAF50; color: white; padding: 3px 10px; border-radius: 3px; font-size: 0.9em; }
        .query-error { color: #f44336; margin-top: 10px; }
        .stats { background: white; padding: 15px; margin-bottom: 20px; border-radius: 5px; }
    </style>
</head>
<body>
    <h1>📝 Query Logs</h1>
    <div class="stats">
        <strong>Total Queries:</strong> """ + str(len(queries)) + """
    </div>
"""

    for query in queries:
        id, timestamp, user_query, groq_response, db_filters, count, exec_time, error = query

        dt = datetime.fromisoformat(timestamp)
        time_str = dt.strftime('%b %d, %Y %I:%M %p')
        criteria = format_criteria(groq_response)

        html += f"""
    <div class="query">
        <div class="query-header">
            <span class="query-id">Query #{id}</span>
            <span class="query-time">{time_str}</span>
        </div>
        <div class="query-text">{user_query}</div>
        {f'<div class="query-criteria"><strong>Criteria:</strong> {criteria}</div>' if criteria else ''}
        <div style="margin-top: 10px;">
            <span class="query-results">{count} results</span>
            <span style="margin-left: 10px; color: #666;">{exec_time:.1f}ms</span>
        </div>
        {f'<div class="query-error"><strong>Error:</strong> {error}</div>' if error else ''}
    </div>
"""

    html += """
</body>
</html>
"""

    output_file = 'query_logs_export.html'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"✅ Exported to {output_file}")
    print(f"   Open in browser: file://{Path(output_file).absolute()}")
    return output_file


if __name__ == '__main__':
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()

        if arg in ['--csv', '-c']:
            export_csv()
        elif arg in ['--excel', '-e', '--xlsx']:
            export_excel()
        elif arg in ['--html', '-h']:
            export_html()
        else:
            print("Usage:")
            print("  python3 view_queries.py              # View in terminal")
            print("  python3 view_queries.py --csv        # Export to CSV")
            print("  python3 view_queries.py --excel      # Export to Excel")
            print("  python3 view_queries.py --html       # Export to HTML")
    else:
        view_terminal()
