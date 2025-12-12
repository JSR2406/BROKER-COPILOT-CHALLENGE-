"""
Database connector for PostgreSQL (Optional)
Falls back to CSV if PostgreSQL is not available
"""

import os
import logging
from typing import List, Dict, Any, Optional
from contextlib import contextmanager

logger = logging.getLogger(__name__)

# Try to import PostgreSQL dependencies
try:
    import psycopg2
    from psycopg2 import pool
    from psycopg2.extras import RealDictCursor
    POSTGRES_AVAILABLE = True
except ImportError:
    POSTGRES_AVAILABLE = False
    logger.warning("psycopg2 not installed. PostgreSQL features disabled. Using CSV fallback.")

class DatabaseConnector:
    """PostgreSQL database connector with connection pooling"""
    
    _connection_pool = None
    _postgres_enabled = False
    
    @classmethod
    def initialize_pool(cls, min_conn=1, max_conn=10):
        """Initialize connection pool"""
        if not POSTGRES_AVAILABLE:
            logger.info("PostgreSQL not available, using CSV data source")
            return False
            
        try:
            cls._connection_pool = psycopg2.pool.SimpleConnectionPool(
                min_conn,
                max_conn,
                host=os.getenv('DB_HOST', 'localhost'),
                port=os.getenv('DB_PORT', 5432),
                database=os.getenv('DB_NAME', 'broker_copilot'),
                user=os.getenv('DB_USER', 'postgres'),
                password=os.getenv('DB_PASSWORD', '')
            )
            cls._postgres_enabled = True
            logger.info("✓ PostgreSQL connection pool initialized")
            return True
        except Exception as e:
            logger.warning(f"PostgreSQL connection failed: {e}. Using CSV fallback.")
            cls._postgres_enabled = False
            return False
    
    @classmethod
    def is_postgres_enabled(cls):
        """Check if PostgreSQL is enabled"""
        return cls._postgres_enabled
    
    @classmethod
    @contextmanager
    def get_connection(cls):
        """Get a connection from the pool"""
        if not cls._postgres_enabled:
            raise RuntimeError("PostgreSQL not enabled")
            
        if cls._connection_pool is None:
            cls.initialize_pool()
        
        conn = cls._connection_pool.getconn()
        try:
            yield conn
        finally:
            cls._connection_pool.putconn(conn)
    
    @classmethod
    @contextmanager
    def get_cursor(cls, dict_cursor=True):
        """Get a cursor from a pooled connection"""
        with cls.get_connection() as conn:
            cursor_factory = RealDictCursor if dict_cursor else None
            cursor = conn.cursor(cursor_factory=cursor_factory)
            try:
                yield cursor
                conn.commit()
            except Exception as e:
                conn.rollback()
                logger.error(f"Database error: {e}")
                raise
            finally:
                cursor.close()
    
    @classmethod
    def execute_query(cls, query: str, params: tuple = None) -> List[Dict[str, Any]]:
        """Execute a SELECT query and return results as list of dicts"""
        if not cls._postgres_enabled:
            raise RuntimeError("PostgreSQL not enabled")
            
        with cls.get_cursor() as cursor:
            cursor.execute(query, params)
            return cursor.fetchall()
    
    @classmethod
    def execute_one(cls, query: str, params: tuple = None) -> Optional[Dict[str, Any]]:
        """Execute a SELECT query and return first result"""
        if not cls._postgres_enabled:
            raise RuntimeError("PostgreSQL not enabled")
            
        with cls.get_cursor() as cursor:
            cursor.execute(query, params)
            return cursor.fetchone()
    
    @classmethod
    def execute_update(cls, query: str, params: tuple = None) -> int:
        """Execute an INSERT/UPDATE/DELETE query and return affected rows"""
        if not cls._postgres_enabled:
            raise RuntimeError("PostgreSQL not enabled")
            
        with cls.get_cursor(dict_cursor=False) as cursor:
            cursor.execute(query, params)
            return cursor.rowcount
    
    @classmethod
    def close_all_connections(cls):
        """Close all connections in the pool"""
        if cls._connection_pool:
            cls._connection_pool.closeall()
            logger.info("All database connections closed")


# Query utilities for common operations (only work if PostgreSQL is enabled)

def get_renewal_pipeline(
    days: int = 90,
    status: Optional[str] = None,
    broker_id: Optional[str] = None,
    limit: int = 100,
    offset: int = 0
) -> List[Dict[str, Any]]:
    """Get renewal pipeline with filters"""
    
    if not DatabaseConnector.is_postgres_enabled():
        return []
    
    query = """
        SELECT *
        FROM renewal_pipeline
        WHERE days_to_expiry <= %s
    """
    params = [days]
    
    if status:
        query += " AND renewal_status_code = %s"
        params.append(status)
    
    if broker_id:
        query += " AND broker_name = %s"
        params.append(broker_id)
    
    query += " ORDER BY priority_score DESC, days_to_expiry ASC"
    query += " LIMIT %s OFFSET %s"
    params.extend([limit, offset])
    
    return DatabaseConnector.execute_query(query, tuple(params))


def get_placement_by_id(placement_id: str) -> Optional[Dict[str, Any]]:
    """Get placement details by ID"""
    if not DatabaseConnector.is_postgres_enabled():
        return None
        
    query = """
        SELECT 
            p.*,
            c.client_name,
            c.client_segment,
            b.broker_name,
            b.specialist_name
        FROM placements p
        LEFT JOIN clients c ON p.client_id = c.client_id
        LEFT JOIN brokers b ON p.broker_id = b.broker_id
        WHERE p.placement_id = %s
    """
    return DatabaseConnector.execute_one(query, (placement_id,))


def get_analytics_summary() -> Dict[str, Any]:
    """Get analytics summary"""
    if not DatabaseConnector.is_postgres_enabled():
        return {}
        
    query = "SELECT * FROM analytics_summary"
    result = DatabaseConnector.execute_one(query)
    return result if result else {}


def get_broker_performance() -> List[Dict[str, Any]]:
    """Get broker performance metrics"""
    if not DatabaseConnector.is_postgres_enabled():
        return []
        
    query = "SELECT * FROM broker_performance LIMIT 50"
    return DatabaseConnector.execute_query(query)


def get_carrier_performance() -> List[Dict[str, Any]]:
    """Get carrier performance metrics"""
    if not DatabaseConnector.is_postgres_enabled():
        return []
        
    query = "SELECT * FROM carrier_performance LIMIT 50"
    return DatabaseConnector.execute_query(query)


def search_placements(search_term: str, limit: int = 20) -> List[Dict[str, Any]]:
    """Search placements by client name or placement name"""
    if not DatabaseConnector.is_postgres_enabled():
        return []
        
    query = """
        SELECT *
        FROM renewal_pipeline
        WHERE 
            client_name ILIKE %s
            OR placement_name ILIKE %s
        ORDER BY priority_score DESC
        LIMIT %s
    """
    search_pattern = f"%{search_term}%"
    return DatabaseConnector.execute_query(query, (search_pattern, search_pattern, limit))


def refresh_materialized_views():
    """Refresh all materialized views"""
    if not DatabaseConnector.is_postgres_enabled():
        return
        
    query = "SELECT refresh_renewal_pipeline()"
    DatabaseConnector.execute_one(query)
    logger.info("Materialized views refreshed")


# Try to initialize connection pool on module import
try:
    if POSTGRES_AVAILABLE:
        DatabaseConnector.initialize_pool()
except Exception as e:
    logger.info(f"PostgreSQL not configured, using CSV data: {e}")
