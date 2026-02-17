"""
Query Logger Module
Logs all user queries, LLM parsing results, and database queries for analysis
"""

import json
import sqlite3
import logging
from datetime import datetime
from typing import Dict, Optional, List
import os

logger = logging.getLogger(__name__)


class QueryLogger:
    """Log all queries for debugging and analysis"""

    def __init__(self, db_path: str = "cache/query_logs.db"):
        self.db_path = db_path
        self._ensure_db_exists()

    def _ensure_db_exists(self):
        """Create the query logs database and table if it doesn't exist"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS query_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                user_query TEXT NOT NULL,
                groq_response TEXT,
                parsed_symbols TEXT,
                parsed_sector TEXT,
                parsed_criteria TEXT,
                database_query_description TEXT,
                database_filters TEXT,
                results_count INTEGER,
                execution_time_ms REAL,
                error_message TEXT,
                session_id TEXT
            )
        """)

        # Create index for faster querying
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_timestamp
            ON query_logs(timestamp)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_session
            ON query_logs(session_id)
        """)

        conn.commit()
        conn.close()

        logger.info(f"Query logs database initialized at: {self.db_path}")

    def log_query(
        self,
        user_query: str,
        groq_response: Optional[Dict] = None,
        database_filters: Optional[Dict] = None,
        results_count: int = 0,
        execution_time_ms: float = 0,
        error_message: Optional[str] = None,
        session_id: Optional[str] = None
    ):
        """
        Log a query execution

        Args:
            user_query: Original natural language query from user
            groq_response: Parsed response from Groq LLM (JSON)
            database_filters: Filters applied to database query
            results_count: Number of results returned
            execution_time_ms: Total execution time in milliseconds
            error_message: Error message if query failed
            session_id: Optional session identifier for grouping queries
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Extract data from groq_response
            parsed_symbols = None
            parsed_sector = None
            parsed_criteria = None
            groq_json = None

            if groq_response:
                groq_json = json.dumps(groq_response, indent=2)
                parsed_symbols = json.dumps(groq_response.get('symbols', []))
                parsed_sector = groq_response.get('sector')
                parsed_criteria = json.dumps(groq_response.get('criteria', {}))

            # Format database filters
            db_filters_json = json.dumps(database_filters, indent=2) if database_filters else None

            # Create human-readable database query description
            db_query_desc = self._format_database_query_description(database_filters)

            cursor.execute("""
                INSERT INTO query_logs (
                    user_query,
                    groq_response,
                    parsed_symbols,
                    parsed_sector,
                    parsed_criteria,
                    database_query_description,
                    database_filters,
                    results_count,
                    execution_time_ms,
                    error_message,
                    session_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_query,
                groq_json,
                parsed_symbols,
                parsed_sector,
                parsed_criteria,
                db_query_desc,
                db_filters_json,
                results_count,
                execution_time_ms,
                error_message,
                session_id
            ))

            conn.commit()
            log_id = cursor.lastrowid
            conn.close()

            logger.info(f"Query logged with ID: {log_id}")

            # Also append to text file for easy access
            self._append_to_text_file(log_id, user_query, results_count, execution_time_ms, error_message)

            return log_id

        except Exception as e:
            logger.error(f"Failed to log query: {e}")
            return None

    def _append_to_text_file(self, log_id: int, user_query: str, results_count: int,
                             execution_time_ms: float, error_message: Optional[str] = None):
        """Append query to past_queries.txt file"""
        try:
            text_file_path = "past_queries.txt"

            # Check if file exists, if not create with header
            if not os.path.exists(text_file_path):
                with open(text_file_path, 'w', encoding='utf-8') as f:
                    f.write('='*100 + '\n')
                    f.write('STOCK UNFOLDED - QUERY HISTORY\n')
                    f.write('='*100 + '\n\n')
                    f.write(f'Last Updated: {datetime.now().strftime("%B %d, %Y at %I:%M %p")}\n')
                    f.write('='*100 + '\n\n')

            # Append new query
            with open(text_file_path, 'a', encoding='utf-8') as f:
                time_str = datetime.now().strftime('%b %d, %Y %I:%M %p')

                f.write(f'Query #{log_id} - {time_str}\n')
                f.write('-'*100 + '\n')
                f.write(f'Question: {user_query}\n')
                f.write(f'Results: {results_count} stocks found\n')
                f.write(f'Speed: {execution_time_ms:.2f}ms\n')

                if error_message:
                    f.write(f'Error: {error_message}\n')

                f.write('\n' + '='*100 + '\n\n')

        except Exception as e:
            logger.warning(f"Failed to append to text file: {e}")

    def _format_database_query_description(self, filters: Optional[Dict]) -> str:
        """Format database filters into human-readable description"""
        if not filters:
            return "No filters applied"

        parts = []

        if filters.get('sector'):
            parts.append(f"Sector = {filters['sector']}")

        if filters.get('pe_max'):
            parts.append(f"PE Ratio < {filters['pe_max']}")

        if filters.get('market_cap_min'):
            parts.append(f"Market Cap > ₹{filters['market_cap_min']:,.0f} Cr")

        if filters.get('market_cap_max'):
            parts.append(f"Market Cap < ₹{filters['market_cap_max']:,.0f} Cr")

        if filters.get('dividend_min'):
            parts.append(f"Dividend Yield > {filters['dividend_min']}%")

        if filters.get('roe_min'):
            parts.append(f"ROE > {filters['roe_min']}%")

        if filters.get('roce_min'):
            parts.append(f"ROCE > {filters['roce_min']}%")

        if filters.get('debt_to_equity_max'):
            parts.append(f"Debt/Equity < {filters['debt_to_equity_max']}")

        if filters.get('promoter_holding_min'):
            parts.append(f"Promoter Holding > {filters['promoter_holding_min']}%")

        if filters.get('institutional_holding_min'):
            parts.append(f"Institutional Holding > {filters['institutional_holding_min']}%")

        if filters.get('sort_by'):
            parts.append(f"Sorted by {filters['sort_by']}")

        return " AND ".join(parts) if parts else "No specific filters"

    def get_recent_queries(self, limit: int = 10, session_id: Optional[str] = None) -> List[Dict]:
        """Get recent query logs"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        if session_id:
            cursor.execute("""
                SELECT * FROM query_logs
                WHERE session_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """, (session_id, limit))
        else:
            cursor.execute("""
                SELECT * FROM query_logs
                ORDER BY timestamp DESC
                LIMIT ?
            """, (limit,))

        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        conn.close()

        return [dict(zip(columns, row)) for row in rows]

    def get_query_stats(self) -> Dict:
        """Get statistics about logged queries"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Total queries
        cursor.execute("SELECT COUNT(*) FROM query_logs")
        total_queries = cursor.fetchone()[0]

        # Queries with errors
        cursor.execute("SELECT COUNT(*) FROM query_logs WHERE error_message IS NOT NULL")
        error_queries = cursor.fetchone()[0]

        # Average execution time
        cursor.execute("SELECT AVG(execution_time_ms) FROM query_logs WHERE execution_time_ms > 0")
        avg_time = cursor.fetchone()[0] or 0

        # Most common sectors
        cursor.execute("""
            SELECT parsed_sector, COUNT(*) as count
            FROM query_logs
            WHERE parsed_sector IS NOT NULL
            GROUP BY parsed_sector
            ORDER BY count DESC
            LIMIT 5
        """)
        top_sectors = cursor.fetchall()

        # Recent activity
        cursor.execute("""
            SELECT DATE(timestamp) as date, COUNT(*) as count
            FROM query_logs
            GROUP BY DATE(timestamp)
            ORDER BY date DESC
            LIMIT 7
        """)
        daily_activity = cursor.fetchall()

        conn.close()

        return {
            "total_queries": total_queries,
            "error_queries": error_queries,
            "success_rate": f"{((total_queries - error_queries) / total_queries * 100):.1f}%" if total_queries > 0 else "0%",
            "avg_execution_time_ms": round(avg_time, 2),
            "top_sectors": [{"sector": s[0], "count": s[1]} for s in top_sectors],
            "daily_activity": [{"date": d[0], "count": d[1]} for d in daily_activity]
        }

    def export_to_json(self, output_file: str = "cache/query_logs_export.json", limit: Optional[int] = None):
        """Export query logs to JSON file"""
        queries = self.get_recent_queries(limit=limit or 1000000)

        with open(output_file, 'w') as f:
            json.dump(queries, f, indent=2, default=str)

        logger.info(f"Exported {len(queries)} queries to {output_file}")
        return output_file

    def export_to_csv(self, output_file: str = "cache/query_logs_export.csv", limit: Optional[int] = None):
        """Export query logs to CSV file"""
        import csv

        queries = self.get_recent_queries(limit=limit or 1000000)

        if not queries:
            logger.warning("No queries to export")
            return None

        with open(output_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=queries[0].keys())
            writer.writeheader()
            writer.writerows(queries)

        logger.info(f"Exported {len(queries)} queries to {output_file}")
        return output_file


# Global logger instance
_logger_instance = None


def get_query_logger() -> QueryLogger:
    """Get or create the global query logger instance"""
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = QueryLogger()
    return _logger_instance
