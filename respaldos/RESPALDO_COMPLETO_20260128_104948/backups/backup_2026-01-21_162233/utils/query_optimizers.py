"""
Query Optimization Utilities
Provides helpers for optimizing SQLAlchemy queries
"""
import logging
from typing import List, Type, Optional
from sqlalchemy.orm import joinedload, selectinload
from sqlalchemy.sql import text


logger = logging.getLogger(__name__)


class QueryOptimizer:
    """Utility class for query optimization"""

    @staticmethod
    def add_index(db, table_name: str, column_names: List[str], index_name: str = None):
        """
        Add index to table columns

        Args:
            db: SQLAlchemy database instance
            table_name: Name of table
            column_names: List of column names to index
            index_name: Custom index name
        """
        try:
            index_name = index_name or f"idx_{table_name}_{'_'.join(column_names)}"
            columns_str = ", ".join(column_names)
            sql = text(f"CREATE INDEX IF NOT EXISTS {index_name} ON {table_name} ({columns_str})")
            db.engine.execute(sql)
            logger.info(f"[OK] Index created: {index_name}")
        except Exception as e:
            logger.warning(f"Index creation failed: {str(e)}")

    @staticmethod
    def eager_load_relationships(query, *relationships):
        """
        Apply eager loading to relationships

        Args:
            query: SQLAlchemy query object
            *relationships: Relationship attributes to eager load

        Returns:
            Modified query with eager loading
        """
        for rel in relationships:
            query = query.options(selectinload(rel))
        logger.debug(f"Applied eager loading: {len(relationships)} relationships")
        return query

    @staticmethod
    def lazy_load_relationships(model):
        """
        Configure lazy loading for model relationships

        Args:
            model: SQLAlchemy model class
        """
        for key, rel in model.__mapper__.relationships.items():
            # Set lazy='select' for lazy loading
            rel.lazy = 'select'
        logger.debug(f"Configured lazy loading for {model.__name__}")

    @staticmethod
    def paginate_query(query, page: int = 1, per_page: int = 20):
        """
        Paginate query results

        Args:
            query: SQLAlchemy query object
            page: Page number (1-indexed)
            per_page: Results per page

        Returns:
            Tuple of (items, total, has_next)
        """
        offset = (page - 1) * per_page
        total = query.count()
        items = query.limit(per_page).offset(offset).all()
        has_next = total > (offset + per_page)

        return items, total, has_next

    @staticmethod
    def count_efficient(query) -> int:
        """
        Count efficiently without loading all records

        Args:
            query: SQLAlchemy query object

        Returns:
            Count of records
        """
        return query.count()

    @staticmethod
    def get_or_404(model: Type, model_id: int):
        """
        Get model by ID or raise 404

        Args:
            model: SQLAlchemy model class
            model_id: ID to fetch

        Returns:
            Model instance
        """
        from flask import abort
        instance = model.query.get(model_id)
        if not instance:
            abort(404, description=f"{model.__name__} not found")
        return instance

    @staticmethod
    def bulk_insert(db, model: Type, items: List[dict]):
        """
        Bulk insert multiple records

        Args:
            db: SQLAlchemy database instance
            model: Model class
            items: List of dictionaries to insert

        Returns:
            Number of inserted records
        """
        try:
            records = [model(**item) for item in items]
            db.session.bulk_save_objects(records)
            db.session.commit()
            logger.info(f"[OK] Bulk inserted {len(records)} records")
            return len(records)
        except Exception as e:
            db.session.rollback()
            logger.error(f"Bulk insert failed: {str(e)}")
            return 0

    @staticmethod
    def bulk_update(db, model: Type, updates: dict):
        """
        Bulk update records

        Args:
            db: SQLAlchemy database instance
            model: Model class
            updates: Dictionary of {id: update_dict}

        Returns:
            Number of updated records
        """
        try:
            count = 0
            for record_id, update_data in updates.items():
                record = model.query.get(record_id)
                if record:
                    for key, value in update_data.items():
                        setattr(record, key, value)
                    count += 1

            db.session.commit()
            logger.info(f"[OK] Bulk updated {count} records")
            return count
        except Exception as e:
            db.session.rollback()
            logger.error(f"Bulk update failed: {str(e)}")
            return 0

    @staticmethod
    def analyze_query_performance(db, query):
        """
        Analyze query performance with EXPLAIN

        Args:
            db: SQLAlchemy database instance
            query: SQLAlchemy query object

        Returns:
            Dictionary with performance info
        """
        try:
            sql_str = str(query.statement.compile(compile_kwargs={"literal_binds": True}))
            explain_query = f"EXPLAIN QUERY PLAN {sql_str}"
            result = db.engine.execute(text(explain_query))
            plan = [dict(row) for row in result]
            return {'sql': sql_str, 'plan': plan}
        except Exception as e:
            logger.warning(f"Query analysis failed: {str(e)}")
            return {'error': str(e)}
