from audit_logger import log_audit

log_audit(
    process_name="Audit Logger Test",
    status="SUCCESS",
    records_processed=1,
    message="Audit logger test completed successfully."
)

print("Audit log test completed.")