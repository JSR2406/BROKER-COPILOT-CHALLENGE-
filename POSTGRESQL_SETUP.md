# Broker Copilot - PostgreSQL Integration Setup Guide

## 📋 Overview

This guide walks you through setting up the PostgreSQL database integration for Broker Copilot with your Techfest sample data.

## 🎯 What's Included

- ✅ Complete PostgreSQL schema with 6 tables + 3 views
- ✅ Data import script for Techfest JSON format
- ✅ Database connector with connection pooling
- ✅ Sample data file (2 records for testing)
- ✅ Analytics and performance views
- ✅ Priority scoring algorithm

## 📁 File Structure

```
broker-copilot/backend/
├── database/
│   ├── schema.sql                      # PostgreSQL database schema
│   ├── import_data_to_postgres.py      # Data import script
│   └── broker_copilot_data.json        # Sample data (replace with your full dataset)
├── app/
│   ├── database.py                     # Database connector module
│   └── ...
├── requirements.txt                     # Updated with psycopg2-binary
└── .env                                 # Environment variables
```

## 🚀 Quick Start

### Step 1: Install PostgreSQL

**Windows:**
```powershell
# Download and install PostgreSQL from:
# https://www.postgresql.org/download/windows/

# Or use Chocolatey:
choco install postgresql
```

**Verify Installation:**
```powershell
psql --version
```

### Step 2: Create Database

```powershell
# Open PostgreSQL command line
psql -U postgres

# Create database
CREATE DATABASE broker_copilot;

# Exit psql
\q
```

### Step 3: Configure Environment Variables

Edit `backend/.env` file:

```env
# Existing variables
GOOGLE_API_KEY=your_gemini_api_key_here
ENVIRONMENT=development
DEBUG=True

# Add PostgreSQL configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=broker_copilot
DB_USER=postgres
DB_PASSWORD=your_postgres_password_here
```

### Step 4: Install Python Dependencies

```powershell
cd backend
pip install -r requirements.txt
```

### Step 5: Create Database Schema

```powershell
# Run schema creation
psql -U postgres -d broker_copilot -f database/schema.sql
```

You should see output like:
```
CREATE EXTENSION
CREATE TABLE
CREATE INDEX
...
CREATE MATERIALIZED VIEW
```

### Step 6: Prepare Your Data

**Option A: Use Sample Data (for testing)**
- The sample file `database/broker_copilot_data.json` has 2 records
- Good for initial testing

**Option B: Use Your Full Techfest Dataset**
1. Place your complete JSON file in `backend/database/`
2. Name it `broker_copilot_data.json`
3. Ensure it follows the same structure as the sample

### Step 7: Import Data

```powershell
cd backend
python database/import_data_to_postgres.py
```

Expected output:
```
============================================================
BROKER COPILOT - DATA IMPORT TO POSTGRESQL
============================================================

📁 Loading data from: C:\...\broker_copilot_data.json
✓ Loaded 2 records from JSON file

✓ Database connection established

Importing data...
------------------------------------------------------------
✓ Imported 2 clients
✓ Imported 2 brokers
✓ Imported 2 carriers
✓ Imported 2 placements
✓ Imported 2 policies
✓ Imported 1 submissions
------------------------------------------------------------

Refreshing materialized views...
✓ Refreshed renewal_pipeline materialized view

============================================================
DATA IMPORT VERIFICATION
============================================================
Clients             :      2 records
Brokers             :      2 records
Carriers            :      2 records
Placements          :      2 records
Policies            :      2 records
Submissions         :      1 records

------------------------------------------------------------
ANALYTICS SUMMARY
------------------------------------------------------------
Total Placements:        2
Fully Renewed:           0
In Progress:             2
Partially Renewed:       0
Out of Scope:            0
Total Premium at Risk:   $1,349,008.25
Expiring in 30 days:     0
Expiring in 90 days:     0
Expiring in 180 days:    0
============================================================

✓ Data import completed successfully!
```

## 📊 Database Schema Details

### Tables

1. **clients** - Client information
   - client_id (PK)
   - client_name
   - client_segment (with CHECK constraint)

2. **brokers** - Broker information
   - broker_id (PK)
   - broker_name
   - specialist_name

3. **carriers** - Insurance carrier information
   - carrier_id (PK)
   - carrier_name
   - integration_status

4. **placements** - Insurance placements
   - placement_id (PK)
   - client_id (FK)
   - broker_id (FK)
   - expiry_date, effective_date
   - renewal_status_code
   - production_code
   - incumbent_indicator

5. **policies** - Policy details
   - policy_id (PK, UUID)
   - placement_id (FK)
   - carrier_id (FK)
   - coverage_type, product_line
   - premiums and commissions
   - participation_status

6. **submissions** - Carrier submissions
   - submission_id (PK, UUID)
   - placement_id (FK)
   - carrier_id (FK)
   - sent_date, response_date
   - declination_reason

### Views

1. **renewal_pipeline** (Materialized View)
   - Combines all tables
   - Calculates priority_score (0-100)
   - Calculates days_to_expiry
   - Optimized with indexes

2. **analytics_summary**
   - Total placements by status
   - Premium at risk
   - Expiry date breakdowns

3. **broker_performance**
   - Placements per broker
   - Renewal rates
   - Premium managed

4. **carrier_performance**
   - Quote/bind rates
   - Participation metrics
   - Integration status

## 🔍 Verifying the Setup

### Test Database Connection

```powershell
psql -U postgres -d broker_copilot -c "SELECT COUNT(*) FROM placements;"
```

### Query Sample Data

```sql
-- View renewal pipeline
SELECT placement_name, client_name, priority_score, days_to_expiry
FROM renewal_pipeline
ORDER BY priority_score DESC;

-- View analytics
SELECT * FROM analytics_summary;

-- View broker performance
SELECT * FROM broker_performance;
```

### Test Python Connection

Create a test file `test_db.py`:

```python
from app.database import DatabaseConnector, get_analytics_summary

# Test connection
summary = get_analytics_summary()
print("Analytics Summary:", summary)
```

Run it:
```powershell
python test_db.py
```

## 🔧 Using the Database Connector

### In Your Backend Code

```python
from app.database import (
    get_renewal_pipeline,
    get_placement_by_id,
    get_analytics_summary,
    search_placements
)

# Get renewal pipeline
pipeline = get_renewal_pipeline(days=90, limit=50)

# Get specific placement
placement = get_placement_by_id("SCR-76fd0b40a1cb")

# Search placements
results = search_placements("Global Technologies")

# Get analytics
analytics = get_analytics_summary()
```

### Available Functions

- `get_renewal_pipeline(days, status, broker_id, limit, offset)` - Get filtered pipeline
- `get_placement_by_id(placement_id)` - Get placement details
- `get_policy_by_placement(placement_id)` - Get policies for placement
- `get_analytics_summary()` - Get analytics summary
- `get_broker_performance()` - Get broker metrics
- `get_carrier_performance()` - Get carrier metrics
- `search_placements(search_term, limit)` - Search by name
- `refresh_materialized_views()` - Refresh views

## 📈 Priority Scoring Algorithm

The system calculates a priority score (0-100) based on:

| Factor | Weight | Scoring |
|--------|--------|---------|
| **Premium at Risk** | 30 points | >$1M: 30pts, $500K-$1M: 20pts, $100K-$500K: 10pts, <$100K: 5pts |
| **Time to Expiry** | 40 points | ≤30 days: 40pts, ≤90 days: 30pts, ≤180 days: 20pts, >180 days: 10pts |
| **Incumbent Status** | 15 points | Incumbent: 15pts, Non-incumbent: 5pts |
| **Carrier Response** | 10 points | Bound: 15pts, Quoted: 10pts, Pending: 5pts, Other: 3pts |
| **Renewal Progress** | 5 points | Fully renewed: 5pts, In progress: 4pts, Partially: 3pts, Other: 1pt |

## 🔄 Refreshing Data

### Manual Refresh

```sql
SELECT refresh_renewal_pipeline();
```

### Automated Refresh (Optional)

Set up a cron job or scheduled task:

```sql
-- Create a function to auto-refresh
CREATE OR REPLACE FUNCTION auto_refresh_pipeline()
RETURNS void AS $$
BEGIN
    REFRESH MATERIALIZED VIEW CONCURRENTLY renewal_pipeline;
END;
$$ LANGUAGE plpgsql;

-- Schedule it (requires pg_cron extension)
-- SELECT cron.schedule('refresh-pipeline', '0 * * * *', 'SELECT auto_refresh_pipeline()');
```

## 🐛 Troubleshooting

### Issue: "psql: command not found"
**Solution**: Add PostgreSQL to your PATH:
```powershell
$env:Path += ";C:\Program Files\PostgreSQL\16\bin"
```

### Issue: "password authentication failed"
**Solution**: Check your `.env` file has the correct password

### Issue: "relation does not exist"
**Solution**: Re-run the schema creation:
```powershell
psql -U postgres -d broker_copilot -f database/schema.sql
```

### Issue: "could not connect to server"
**Solution**: Start PostgreSQL service:
```powershell
# Windows
net start postgresql-x64-16

# Or use Services app
services.msc
```

### Issue: Import script can't find data file
**Solution**: Ensure `broker_copilot_data.json` is in `backend/database/` directory

## 📝 Next Steps

1. **Replace Sample Data**: Add your full Techfest dataset
2. **Integrate with Agents**: Update agents to use database queries
3. **Add API Endpoints**: Create FastAPI endpoints for database queries
4. **Set Up Monitoring**: Add logging and performance monitoring
5. **Configure Backups**: Set up automated database backups

## 🔒 Production Considerations

Before deploying to production:

1. **Security**
   - Use strong passwords
   - Enable SSL connections
   - Restrict database access by IP
   - Use environment-specific credentials

2. **Performance**
   - Adjust connection pool size
   - Add additional indexes as needed
   - Monitor query performance
   - Schedule materialized view refreshes

3. **Backup**
   - Set up automated backups
   - Test restore procedures
   - Store backups securely

4. **Monitoring**
   - Enable query logging
   - Monitor connection pool usage
   - Set up alerts for errors
   - Track query performance

## 📚 Additional Resources

- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [psycopg2 Documentation](https://www.psycopg.org/docs/)
- [FastAPI Database Integration](https://fastapi.tiangolo.com/tutorial/sql-databases/)

---

**Need Help?**
- Check the troubleshooting section above
- Review PostgreSQL logs: `C:\Program Files\PostgreSQL\16\data\log\`
- Test connection with `psql` command line tool
