"""
Database setup script
Creates tables and initial schema for the trading system
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
import yaml

# Load environment variables
load_dotenv()


def load_config():
    """Load configuration"""
    config_path = Path(__file__).parent.parent / 'config' / 'config.yaml'

    with open(config_path, 'r') as f:
        config_str = f.read()

    # Replace environment variables
    for key, value in os.environ.items():
        config_str = config_str.replace(f'${{{key}}}', value)

    return yaml.safe_load(config_str)


def setup_postgresql(config):
    """Setup PostgreSQL database"""
    try:
        import psycopg2
        from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
    except ImportError:
        print("❌ psycopg2 not installed. Run: pip install psycopg2-binary")
        return False

    db_config = config['database']

    try:
        # Connect to PostgreSQL server
        conn = psycopg2.connect(
            host=db_config['host'],
            port=db_config['port'],
            user=db_config['user'],
            password=db_config['password'],
            database='postgres'  # Connect to default database
        )

        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()

        # Create database if not exists
        db_name = db_config['name']

        cursor.execute(
            f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{db_name}'"
        )

        if not cursor.fetchone():
            print(f"Creating database: {db_name}")
            cursor.execute(f"CREATE DATABASE {db_name}")
            print(f"✓ Database '{db_name}' created successfully")
        else:
            print(f"ℹ️  Database '{db_name}' already exists")

        cursor.close()
        conn.close()

        # Now create tables
        from utils.database import DatabaseManager, Base

        print("\nCreating tables...")

        db_manager = DatabaseManager(db_config)

        if db_manager.engine:
            Base.metadata.create_all(db_manager.engine)
            print("✓ Tables created successfully")

            # List created tables
            from sqlalchemy import inspect
            inspector = inspect(db_manager.engine)
            tables = inspector.get_table_names()

            print(f"\nCreated tables: {', '.join(tables)}")

        return True

    except Exception as e:
        print(f"❌ Error setting up PostgreSQL: {str(e)}")
        return False


def setup_sqlite(config):
    """Setup SQLite database (fallback)"""
    print("Setting up SQLite database...")

    try:
        from utils.database import DatabaseManager, Base

        # Modify config for SQLite
        db_config = config['database'].copy()
        db_config['type'] = 'sqlite'
        db_config['name'] = 'trading_system'

        db_manager = DatabaseManager(db_config)

        if db_manager.engine:
            Base.metadata.create_all(db_manager.engine)
            print("✓ SQLite database created successfully")

            # List created tables
            from sqlalchemy import inspect
            inspector = inspect(db_manager.engine)
            tables = inspector.get_table_names()

            print(f"\nCreated tables: {', '.join(tables)}")

            return True

    except Exception as e:
        print(f"❌ Error setting up SQLite: {str(e)}")
        return False


def main():
    """Main setup function"""
    print("=" * 60)
    print("  KuCoin Trading System - Database Setup")
    print("=" * 60)
    print()

    try:
        # Load configuration
        config = load_config()
        db_config = config.get('database', {})
        db_type = db_config.get('type', 'postgresql')

        print(f"Database type: {db_type}")
        print(f"Host: {db_config.get('host', 'N/A')}")
        print(f"Database: {db_config.get('name', 'N/A')}")
        print()

        # Setup based on type
        if db_type == 'postgresql':
            success = setup_postgresql(config)

            if not success:
                print("\n⚠️  PostgreSQL setup failed. Trying SQLite as fallback...")
                success = setup_sqlite(config)
        else:
            success = setup_sqlite(config)

        if success:
            print("\n" + "=" * 60)
            print("✅ Database setup complete!")
            print("=" * 60)
        else:
            print("\n" + "=" * 60)
            print("❌ Database setup failed")
            print("=" * 60)
            sys.exit(1)

    except FileNotFoundError:
        print("❌ Configuration file not found: config/config.yaml")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
