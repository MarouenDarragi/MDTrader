"""
Script to run the Streamlit dashboard
"""

import sys
import subprocess
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def main():
    """Run the dashboard"""
    dashboard_path = Path(__file__).parent.parent / 'monitoring' / 'dashboard.py'

    print("Starting KuCoin Trading System Dashboard...")
    print("Dashboard will be available at: http://localhost:8501")
    print("Press Ctrl+C to stop")
    print()

    try:
        subprocess.run([
            'streamlit',
            'run',
            str(dashboard_path),
            '--server.port', '8501',
            '--server.headless', 'true'
        ])
    except KeyboardInterrupt:
        print("\nDashboard stopped")
    except Exception as e:
        print(f"Error running dashboard: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
