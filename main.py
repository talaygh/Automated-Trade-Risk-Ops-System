import subprocess
import sys
from scripts.audit_logger import log_audit


def run_step(step_name, script_path):
    print(f"\nRunning: {step_name}")

    result = subprocess.run(
        [sys.executable, script_path],
        capture_output=True,
        text=True
    )

    if result.stdout:
        print(result.stdout)

    if result.stderr:
        print(result.stderr)

    if result.returncode != 0:
        log_audit(
            process_name=step_name,
            status="FAILED",
            records_processed=0,
            message=result.stderr
        )
        raise Exception(f"{step_name} failed.")

    log_audit(
        process_name=step_name,
        status="SUCCESS",
        records_processed=0,
        message="Step completed successfully."
    )

    print(f"Completed: {step_name}")


def main():
    print("Starting Automated Trade Risk Ops System")

    steps = [
        ("Create Sample Trade Data", "scripts/create_sample_data.py"),
        ("Load Trade Data to MySQL", "scripts/load_data.py"),
        ("Calculate Positions", "scripts/position_engine.py"),
        ("Run Risk Checks", "scripts/risk_engine.py"),
        ("Run Broker Reconciliation", "scripts/reconciliation_engine.py"),
        ("Generate Daily Report", "scripts/report_generator.py"),
        ("Create Dashboard SQL Views", "scripts/create_dashboard_views.py"),
        ("Export Dashboard Data", "scripts/export_dashboard_data.py"),
    ]

    for step_name, script_path in steps:
        run_step(step_name, script_path)

    print("\nFull pipeline completed successfully.")


if __name__ == "__main__":
    main()