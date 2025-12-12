# Broker Copilot - Database Quick Reference

## 🚀 Quick Commands

### Database Management

```powershell
# Create database
createdb broker_copilot

# Connect to database
psql -U postgres -d broker_copilot

# List databases
psql -U postgres -l

# Drop database (CAREFUL!)
dropdb broker_copilot
```

### Schema Operations

```powershell
# Create schema
psql -U postgres -d broker_copilot -f backend/database/schema.sql

# List tables
psql -U postgres -d broker_copilot -c "\dt"

# List views
psql -U postgres -d broker_copilot -c "\dv"

# List materialized views
psql -U postgres -d broker_copilot -c "\dm"

# Describe table
psql -U postgres -d broker_copilot -c "\d placements"
```

### Data Import

```powershell
# Import data
cd backend
python database/import_data_to_postgres.py

# Import with verbose output
python database/import_data_to_postgres.py -v
```

### Common Queries

```sql
-- Count records in each table
SELECT 'clients' as table_name, COUNT(*) FROM clients
UNION ALL
SELECT 'brokers', COUNT(*) FROM brokers
UNION ALL
SELECT 'carriers', COUNT(*) FROM carriers
UNION ALL
SELECT 'placements', COUNT(*) FROM placements
UNION ALL
SELECT 'policies', COUNT(*) FROM policies
UNION ALL
SELECT 'submissions', COUNT(*) FROM submissions;

-- View analytics summary
SELECT * FROM analytics_summary;

-- View top 10 priority placements
SELECT 
    placement_name,
    client_name,
    priority_score,
    days_to_expiry,
    premium_at_risk
FROM renewal_pipeline
ORDER BY priority_score DESC
LIMIT 10;

-- View broker performance
SELECT * FROM broker_performance;

-- View carrier performance
SELECT * FROM carrier_performance;

-- Search placements
SELECT * FROM renewal_pipeline
WHERE client_name ILIKE '%Global%'
   OR placement_name ILIKE '%Global%';

-- Placements expiring soon
SELECT * FROM renewal_pipeline
WHERE days_to_expiry <= 30
ORDER BY days_to_expiry ASC;

-- High-value placements
SELECT * FROM renewal_pipeline
WHERE premium_at_risk > 1000000
ORDER BY premium_at_risk DESC;
```

### Materialized View Management

```sql
-- Refresh materialized view
REFRESH MATERIALIZED VIEW renewal_pipeline;

-- Refresh concurrently (allows reads during refresh)
REFRESH MATERIALIZED VIEW CONCURRENTLY renewal_pipeline;

-- Using the function
SELECT refresh_renewal_pipeline();
```

---

## 🐍 Python Quick Reference

### Basic Connection

```python
from app.database import DatabaseConnector

# Execute query
results = DatabaseConnector.execute_query(
    "SELECT * FROM placements WHERE client_id = %s",
    ("SCR-0b810b6f4c20",)
)

# Execute single result
result = DatabaseConnector.execute_one(
    "SELECT * FROM placements WHERE placement_id = %s",
    ("SCR-76fd0b40a1cb",)
)
```

### Using Utility Functions

```python
from app.database import (
    get_renewal_pipeline,
    get_placement_by_id,
    get_analytics_summary,
    get_broker_performance,
    get_carrier_performance,
    search_placements,
    refresh_materialized_views
)

# Get pipeline
pipeline = get_renewal_pipeline(days=90, limit=50)

# Get specific placement
placement = get_placement_by_id("SCR-76fd0b40a1cb")

# Get analytics
analytics = get_analytics_summary()

# Search
results = search_placements("Global Technologies")

# Refresh views
refresh_materialized_views()
```

### Filtering and Sorting

```python
# Get high-priority placements
high_priority = get_renewal_pipeline(
    days=90,
    limit=20
)
high_priority = [p for p in high_priority if p['priority_score'] > 70]

# Get placements for specific broker
broker_pipeline = get_renewal_pipeline(
    days=90,
    broker_id="Kimberly Jackson"
)

# Get placements by status
in_progress = get_renewal_pipeline(
    days=180,
    status="RENEWAL_STATUS_IN_PROGRESS"
)
```

---

## 🔧 Maintenance Commands

### Backup

```powershell
# Backup database
pg_dump -U postgres broker_copilot > backup.sql

# Backup with timestamp
pg_dump -U postgres broker_copilot > backup_$(Get-Date -Format "yyyyMMdd_HHmmss").sql

# Backup specific table
pg_dump -U postgres -t placements broker_copilot > placements_backup.sql
```

### Restore

```powershell
# Restore database
psql -U postgres -d broker_copilot < backup.sql

# Restore specific table
psql -U postgres -d broker_copilot < placements_backup.sql
```

### Performance

```sql
-- Analyze tables
ANALYZE;

-- Vacuum tables
VACUUM;

-- Reindex
REINDEX DATABASE broker_copilot;

-- Check table sizes
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

---

## 🐛 Troubleshooting

### Connection Issues

```powershell
# Check if PostgreSQL is running
Get-Service postgresql*

# Start PostgreSQL service
net start postgresql-x64-16

# Check connection
psql -U postgres -c "SELECT version();"
```

### Permission Issues

```sql
-- Grant all privileges
GRANT ALL PRIVILEGES ON DATABASE broker_copilot TO postgres;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO postgres;
```

### Reset Database

```powershell
# Drop and recreate
dropdb broker_copilot
createdb broker_copilot
psql -U postgres -d broker_copilot -f backend/database/schema.sql
python backend/database/import_data_to_postgres.py
```

---

## 📊 Data Validation

### Check Data Integrity

```sql
-- Check for orphaned records
SELECT p.placement_id 
FROM placements p
LEFT JOIN clients c ON p.client_id = c.client_id
WHERE c.client_id IS NULL;

-- Check for missing data
SELECT 
    COUNT(*) as total,
    COUNT(expiry_date) as with_expiry,
    COUNT(*) - COUNT(expiry_date) as missing_expiry
FROM placements;

-- Check priority score distribution
SELECT 
    CASE 
        WHEN priority_score >= 76 THEN '76-100 (Critical)'
        WHEN priority_score >= 51 THEN '51-75 (High)'
        WHEN priority_score >= 26 THEN '26-50 (Medium)'
        ELSE '0-25 (Low)'
    END as priority_range,
    COUNT(*) as count
FROM renewal_pipeline
GROUP BY priority_range
ORDER BY MIN(priority_score) DESC;
```

---

## 🔍 Useful Queries

### Business Intelligence

```sql
-- Premium by product line
SELECT 
    product_line,
    COUNT(*) as placement_count,
    SUM(premium_at_risk) as total_premium,
    AVG(priority_score) as avg_priority
FROM renewal_pipeline
GROUP BY product_line
ORDER BY total_premium DESC;

-- Renewals by month
SELECT 
    TO_CHAR(expiry_date, 'YYYY-MM') as expiry_month,
    COUNT(*) as placement_count,
    SUM(premium_at_risk) as total_premium
FROM renewal_pipeline
GROUP BY expiry_month
ORDER BY expiry_month;

-- Client segment analysis
SELECT 
    client_segment,
    COUNT(*) as placement_count,
    SUM(premium_at_risk) as total_premium,
    AVG(priority_score) as avg_priority
FROM renewal_pipeline
GROUP BY client_segment;

-- Carrier participation
SELECT 
    carrier_name,
    COUNT(*) as placement_count,
    AVG(participation_percentage) as avg_participation,
    SUM(premium_at_risk) as total_premium
FROM renewal_pipeline
GROUP BY carrier_name
ORDER BY total_premium DESC;
```

---

## 🎯 Performance Tips

1. **Use materialized views** for expensive queries
2. **Refresh views** during off-peak hours
3. **Add indexes** for frequently filtered columns
4. **Use connection pooling** (already implemented)
5. **Cache results** for 5 minutes in application layer
6. **Limit result sets** with LIMIT clause
7. **Use EXPLAIN ANALYZE** to optimize slow queries

```sql
-- Example: Analyze query performance
EXPLAIN ANALYZE
SELECT * FROM renewal_pipeline
WHERE days_to_expiry <= 30
ORDER BY priority_score DESC;
```

---

## 📝 Environment Variables

```env
# Required
GOOGLE_API_KEY=your_gemini_api_key
DB_HOST=localhost
DB_PORT=5432
DB_NAME=broker_copilot
DB_USER=postgres
DB_PASSWORD=your_password

# Optional
GOOGLE_CLOUD_PROJECT=your-project-id
VERTEX_AI_LOCATION=us-central1
PORT=8000
LOG_LEVEL=INFO
```

---

## 🔗 Quick Links

- **Setup Guide**: `POSTGRESQL_SETUP.md`
- **Agent Prompts**: `ANTIGRAVITY_AGENT_PROMPTS.md`
- **Implementation Checklist**: `IMPLEMENTATION_CHECKLIST.md`
- **Integration Summary**: `INTEGRATION_SUMMARY.md`

---

## 💡 Pro Tips

1. **Always backup** before schema changes
2. **Test queries** in psql before using in code
3. **Use transactions** for multi-step operations
4. **Monitor query performance** regularly
5. **Keep materialized views** refreshed
6. **Use parameterized queries** to prevent SQL injection
7. **Log all database operations** for debugging

---

*Quick Reference for Broker Copilot Database Operations*
