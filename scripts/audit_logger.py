from sqlalchemy import text
from scripts.db_connection import get_engine

def log_audit(process_name, status, records_processed, message):
    engine = get_engine()

    query = text("""
        INSERT INTO audit_log (
            process_name,
            status,
            records_processed,
            message
        )
        VALUES (
            :process_name,
            :status,
            :records_processed,
            :message
        );
    """)

    with engine.begin() as conn:
        conn.execute(query, {
            "process_name": process_name,
            "status": status,
            "records_processed": records_processed,
            "message": message
        })