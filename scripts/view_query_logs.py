#!/usr/bin/env python3
"""
View Query Logs
Display recent queries, statistics, and export logs
"""

import sys
import os
import json
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from query_logger import get_query_logger


def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80)


def print_query(query, index=None):
    """Print a single query in formatted way"""
    prefix = f"[{index}] " if index is not None else ""

    print(f"\n{prefix}{'─' * 76}")
    print(f"🕐 Timestamp: {query['timestamp']}")
    print(f"👤 User Query: {query['user_query']}")

    # Parse Groq response
    if query['groq_response']:
        try:
            groq_data = json.loads(query['groq_response'])
            print(f"\n🤖 Groq Interpretation:")
            if groq_data.get('symbols'):
                print(f"   Symbols: {', '.join(groq_data['symbols'])}")
            if groq_data.get('sector'):
                print(f"   Sector: {groq_data['sector']}")
            if groq_data.get('criteria'):
                print(f"   Criteria: {json.dumps(groq_data['criteria'], indent=6)}")
            if groq_data.get('explanation'):
                print(f"   Explanation: {groq_data['explanation']}")
        except:
            print(f"\n🤖 Groq Response: {query['groq_response'][:100]}...")

    # Database query
    if query['database_query_description']:
        print(f"\n💾 Database Query: {query['database_query_description']}")

    # Results
    print(f"\n📊 Results: {query['results_count']} stocks")
    print(f"⏱️  Execution Time: {query['execution_time_ms']:.2f}ms")

    # Error
    if query['error_message']:
        print(f"\n❌ Error: {query['error_message']}")


def show_recent_queries(limit=10):
    """Show recent queries"""
    print_header(f"Recent {limit} Queries")

    query_log = get_query_logger()
    queries = query_log.get_recent_queries(limit=limit)

    if not queries:
        print("\n📭 No queries logged yet.")
        return

    for i, query in enumerate(queries, 1):
        print_query(query, index=i)


def show_statistics():
    """Show query statistics"""
    print_header("Query Statistics")

    query_log = get_query_logger()
    stats = query_log.get_query_stats()

    print(f"\n📈 Total Queries: {stats['total_queries']}")
    print(f"✅ Success Rate: {stats['success_rate']}")
    print(f"❌ Failed Queries: {stats['error_queries']}")
    print(f"⏱️  Avg Execution Time: {stats['avg_execution_time_ms']:.2f}ms")

    if stats['top_sectors']:
        print(f"\n🏢 Top Sectors Queried:")
        for sector_data in stats['top_sectors']:
            print(f"   • {sector_data['sector']}: {sector_data['count']} queries")

    if stats['daily_activity']:
        print(f"\n📅 Recent Activity (Last 7 Days):")
        for day in stats['daily_activity']:
            print(f"   • {day['date']}: {day['count']} queries")


def export_logs(format='json'):
    """Export query logs"""
    query_log = get_query_logger()

    if format == 'json':
        output_file = query_log.export_to_json()
        print(f"\n✅ Exported to: {output_file}")
    elif format == 'csv':
        output_file = query_log.export_to_csv()
        print(f"\n✅ Exported to: {output_file}")
    else:
        print(f"\n❌ Unknown format: {format}")


def search_queries(keyword):
    """Search queries by keyword"""
    print_header(f"Queries containing: '{keyword}'")

    query_log = get_query_logger()
    all_queries = query_log.get_recent_queries(limit=1000)

    matching = [q for q in all_queries if keyword.lower() in q['user_query'].lower()]

    if not matching:
        print(f"\n📭 No queries found containing '{keyword}'")
        return

    print(f"\n✅ Found {len(matching)} matching queries:\n")
    for i, query in enumerate(matching, 1):
        print_query(query, index=i)


def main():
    """Main function"""
    import argparse

    parser = argparse.ArgumentParser(description='View and analyze query logs')
    parser.add_argument('--recent', type=int, default=10, help='Show N recent queries (default: 10)')
    parser.add_argument('--stats', action='store_true', help='Show query statistics')
    parser.add_argument('--export', choices=['json', 'csv'], help='Export logs to file')
    parser.add_argument('--search', type=str, help='Search queries by keyword')
    parser.add_argument('--all', action='store_true', help='Show all queries')

    args = parser.parse_args()

    # If no arguments, show recent queries
    if not any([args.stats, args.export, args.search, args.all]):
        show_recent_queries(limit=args.recent)
        return

    # Execute requested actions
    if args.stats:
        show_statistics()

    if args.all:
        show_recent_queries(limit=10000)

    if args.search:
        search_queries(args.search)

    if args.export:
        export_logs(format=args.export)


if __name__ == '__main__':
    main()
