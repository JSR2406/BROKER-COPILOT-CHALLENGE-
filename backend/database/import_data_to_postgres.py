"""
Broker Copilot - Data Import Script for Antigravity
Imports Techfest sample data into PostgreSQL database
"""

import json
import psycopg2
from psycopg2.extras import execute_batch
from datetime import datetime
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', 5432),
    'database': os.getenv('DB_NAME', 'broker_copilot'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'your_password')
}

def connect_db():
    """Establish database connection"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print("✓ Database connection established")
        return conn
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        raise

def parse_date(date_str):
    """Parse date string to datetime object"""
    if not date_str or date_str == '-':
        return None
    try:
        # Handle DD/MM/YY format
        return datetime.strptime(date_str, '%d/%m/%y').date()
    except:
        try:
            # Handle YYYY-MM-DD format
            return datetime.strptime(date_str, '%Y-%m-%d').date()
        except:
            return None

def parse_timestamp(ts_str):
    """Parse timestamp string to datetime object"""
    if not ts_str or ts_str == '-':
        return None
    try:
        # Handle ISO format with timezone
        return datetime.fromisoformat(ts_str.replace('Z', '+00:00'))
    except:
        try:
            # Handle ISO format without timezone
            return datetime.fromisoformat(ts_str)
        except:
            return None

def import_clients(conn, data):
    """Import clients table"""
    cursor = conn.cursor()
    
    # Extract unique clients
    clients_dict = {}
    for record in data:
        client_id = record['client']['id']
        if client_id not in clients_dict:
            clients_dict[client_id] = {
                'id': client_id,
                'name': record['client']['name'],
                'segment': record['client']['segment']
            }
    
    client_data = [
        (c['id'], c['name'], c['segment'])
        for c in clients_dict.values()
    ]
    
    query = """
        INSERT INTO clients (client_id, client_name, client_segment)
        VALUES (%s, %s, %s)
        ON CONFLICT (client_id) DO UPDATE SET
            client_name = EXCLUDED.client_name,
            client_segment = EXCLUDED.client_segment,
            updated_at = CURRENT_TIMESTAMP
    """
    
    execute_batch(cursor, query, client_data)
    conn.commit()
    print(f"✓ Imported {len(client_data)} clients")
    cursor.close()

def import_brokers(conn, data):
    """Import brokers table"""
    cursor = conn.cursor()
    
    # Extract unique brokers
    brokers_dict = {}
    for record in data:
        broker_id = record['broker']['id']
        if broker_id not in brokers_dict:
            brokers_dict[broker_id] = {
                'id': broker_id,
                'name': record['broker']['name'],
                'specialist': record['broker'].get('specialist', None)
            }
    
    broker_data = [
        (b['id'], b['name'], b['specialist'])
        for b in brokers_dict.values()
    ]
    
    query = """
        INSERT INTO brokers (broker_id, broker_name, specialist_name)
        VALUES (%s, %s, %s)
        ON CONFLICT (broker_id) DO UPDATE SET
            broker_name = EXCLUDED.broker_name,
            specialist_name = EXCLUDED.specialist_name,
            updated_at = CURRENT_TIMESTAMP
    """
    
    execute_batch(cursor, query, broker_data)
    conn.commit()
    print(f"✓ Imported {len(broker_data)} brokers")
    cursor.close()

def import_carriers(conn, data):
    """Import carriers table"""
    cursor = conn.cursor()
    
    # Extract unique carriers
    carriers_dict = {}
    for record in data:
        carrier_id = record['carrier']['id']
        if carrier_id not in carriers_dict:
            carriers_dict[carrier_id] = {
                'id': carrier_id,
                'name': record['carrier']['name'],
                'integration': record['carrier'].get('integration', 'Not Applicable')
            }
    
    carrier_data = [
        (c['id'], c['name'], c['integration'])
        for c in carriers_dict.values()
    ]
    
    query = """
        INSERT INTO carriers (carrier_id, carrier_name, integration_status)
        VALUES (%s, %s, %s)
        ON CONFLICT (carrier_id) DO UPDATE SET
            carrier_name = EXCLUDED.carrier_name,
            integration_status = EXCLUDED.integration_status,
            updated_at = CURRENT_TIMESTAMP
    """
    
    execute_batch(cursor, query, carrier_data)
    conn.commit()
    print(f"✓ Imported {len(carrier_data)} carriers")
    cursor.close()

def import_placements(conn, data):
    """Import placements table"""
    cursor = conn.cursor()
    
    placement_data = []
    for record in data:
        placement = record['placement']
        placement_data.append((
            placement['id'],
            placement['name'],
            record['client']['id'],
            record['broker']['id'],
            parse_timestamp(placement.get('created_date')),
            parse_date(placement.get('effective_date')),
            parse_date(placement.get('expiry_date')),
            placement.get('status'),
            placement.get('renewal_status'),
            placement.get('renewal_status_code'),
            placement.get('production_code'),
            record['flags'].get('is_incumbent', False)
        ))
    
    query = """
        INSERT INTO placements (
            placement_id, placement_name, client_id, broker_id,
            created_date, effective_date, expiry_date, status,
            renewal_status, renewal_status_code, production_code,
            incumbent_indicator
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (placement_id) DO UPDATE SET
            placement_name = EXCLUDED.placement_name,
            client_id = EXCLUDED.client_id,
            broker_id = EXCLUDED.broker_id,
            created_date = EXCLUDED.created_date,
            effective_date = EXCLUDED.effective_date,
            expiry_date = EXCLUDED.expiry_date,
            status = EXCLUDED.status,
            renewal_status = EXCLUDED.renewal_status,
            renewal_status_code = EXCLUDED.renewal_status_code,
            production_code = EXCLUDED.production_code,
            incumbent_indicator = EXCLUDED.incumbent_indicator,
            updated_at = CURRENT_TIMESTAMP
    """
    
    execute_batch(cursor, query, placement_data)
    conn.commit()
    print(f"✓ Imported {len(placement_data)} placements")
    cursor.close()

def import_policies(conn, data):
    """Import policies table"""
    cursor = conn.cursor()
    
    policy_data = []
    for record in data:
        policy = record['policy']
        premium = policy.get('premium', {})
        commission = policy.get('commission', {})
        carrier = record['carrier']
        flags = record['flags']
        
        policy_data.append((
            record['placement']['id'],
            carrier['id'],
            policy.get('coverage'),
            policy.get('product_line'),
            policy.get('limit'),
            premium.get('coverage_amount'),
            premium.get('tria'),
            premium.get('total'),
            commission.get('percentage'),
            commission.get('amount'),
            carrier.get('participation_status'),
            carrier.get('participation_percentage'),
            carrier.get('integration'),
            flags.get('is_incumbent', False),
            flags.get('is_renewal', False),
            flags.get('non_admitted_market', False)
        ))
    
    query = """
        INSERT INTO policies (
            placement_id, carrier_id, coverage_type, product_line,
            policy_limit, coverage_premium, tria_premium, total_premium,
            commission_percentage, commission_amount, participation_status,
            participation_percentage, integration_status, is_incumbent,
            is_renewal, non_admitted_market
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    
    execute_batch(cursor, query, policy_data)
    conn.commit()
    print(f"✓ Imported {len(policy_data)} policies")
    cursor.close()

def import_submissions(conn, data):
    """Import submissions table"""
    cursor = conn.cursor()
    
    submission_data = []
    for record in data:
        submission = record.get('submission', {})
        if submission:
            submission_data.append((
                record['placement']['id'],
                record['carrier']['id'],
                parse_date(submission.get('sent_date')),
                parse_date(submission.get('response_date')),
                submission.get('declination_reason')
            ))
    
    if submission_data:
        query = """
            INSERT INTO submissions (
                placement_id, carrier_id, sent_date, response_date,
                declination_reason
            )
            VALUES (%s, %s, %s, %s, %s)
        """
        
        execute_batch(cursor, query, submission_data)
        conn.commit()
        print(f"✓ Imported {len(submission_data)} submissions")
    else:
        print("⚠ No submission data to import")
    
    cursor.close()

def refresh_materialized_views(conn):
    """Refresh materialized views"""
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT refresh_renewal_pipeline();")
        conn.commit()
        print("✓ Refreshed renewal_pipeline materialized view")
    except Exception as e:
        print(f"⚠ Could not refresh materialized view: {e}")
    
    cursor.close()

def verify_import(conn):
    """Verify data import with summary statistics"""
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("DATA IMPORT VERIFICATION")
    print("="*60)
    
    # Count records in each table
    tables = ['clients', 'brokers', 'carriers', 'placements', 'policies', 'submissions']
    
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"{table.capitalize():20s}: {count:6d} records")
    
    # Analytics summary
    try:
        cursor.execute("SELECT * FROM analytics_summary")
        analytics = cursor.fetchone()
        if analytics:
            print("\n" + "-"*60)
            print("ANALYTICS SUMMARY")
            print("-"*60)
            print(f"Total Placements:        {analytics[0]}")
            print(f"Fully Renewed:           {analytics[1]}")
            print(f"In Progress:             {analytics[2]}")
            print(f"Partially Renewed:       {analytics[3]}")
            print(f"Out of Scope:            {analytics[4]}")
            print(f"Total Premium at Risk:   ${analytics[5]:,.2f}" if analytics[5] else "N/A")
            print(f"Expiring in 30 days:     {analytics[9]}")
            print(f"Expiring in 90 days:     {analytics[10]}")
            print(f"Expiring in 180 days:    {analytics[11]}")
    except Exception as e:
        print(f"⚠ Could not fetch analytics: {e}")
    
    print("="*60 + "\n")
    cursor.close()

def main():
    """Main import function"""
    print("\n" + "="*60)
    print("BROKER COPILOT - DATA IMPORT TO POSTGRESQL")
    print("="*60 + "\n")
    
    # Find data file
    data_file = Path(__file__).parent / 'broker_copilot_data.json'
    
    if not data_file.exists():
        # Try alternative locations
        alt_locations = [
            Path(__file__).parent.parent / 'data' / 'broker_copilot_data.json',
            Path(__file__).parent.parent / 'broker_copilot_data.json',
            Path.cwd() / 'broker_copilot_data.json'
        ]
        
        for alt_file in alt_locations:
            if alt_file.exists():
                data_file = alt_file
                break
        else:
            print(f"✗ Data file not found. Searched locations:")
            print(f"  - {Path(__file__).parent / 'broker_copilot_data.json'}")
            for alt in alt_locations:
                print(f"  - {alt}")
            return
    
    print(f"📁 Loading data from: {data_file}")
    
    # Load JSON data
    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"✓ Loaded {len(data)} records from JSON file\n")
    except Exception as e:
        print(f"✗ Failed to load JSON data: {e}")
        return
    
    # Connect to database
    try:
        conn = connect_db()
    except:
        return
    
    # Import data in order (respecting foreign key constraints)
    try:
        print("\nImporting data...")
        print("-" * 60)
        
        import_clients(conn, data)
        import_brokers(conn, data)
        import_carriers(conn, data)
        import_placements(conn, data)
        import_policies(conn, data)
        import_submissions(conn, data)
        
        print("-" * 60)
        print("\nRefreshing materialized views...")
        refresh_materialized_views(conn)
        
        # Verify import
        verify_import(conn)
        
        print("✓ Data import completed successfully!\n")
        
    except Exception as e:
        print(f"\n✗ Import failed: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()
        print("Database connection closed.")

if __name__ == "__main__":
    main()
