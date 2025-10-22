"""
Database operations for Product Hunt products
"""
import os
import logging
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError
from src.models import Base, Product

logger = logging.getLogger(__name__)


class Database:
    """Database handler for Product Hunt products"""

    def __init__(self, db_path='data/products.db'):
        """
        Initialize database connection

        Args:
            db_path: Path to SQLite database file
        """
        # Create data directory if it doesn't exist
        db_dir = os.path.dirname(db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)

        # Create database engine
        self.engine = create_engine(f'sqlite:///{db_path}')

        # Create tables if they don't exist
        Base.metadata.create_all(self.engine)

        # Create session factory
        Session = sessionmaker(bind=self.engine)
        self.session = Session()

        logger.info(f"Database initialized at {db_path}")

    def add_product(self, product_data):
        """
        Add a product to the database

        Args:
            product_data: Dictionary containing product information

        Returns:
            Product object if successful, None otherwise
        """
        try:
            product = Product(
                product_id=product_data['product_id'],
                name=product_data['name'],
                tagline=product_data.get('tagline', ''),
                description=product_data.get('description', ''),
                votes=product_data.get('votes', 0),
                url=product_data.get('url', ''),
                thumbnail_url=product_data.get('thumbnail_url', ''),
                featured_at=product_data['featured_at'],
                rank=product_data['rank']
            )

            self.session.add(product)
            self.session.commit()
            logger.info(f"Added product: {product.name} (Rank: {product.rank})")
            return product

        except IntegrityError:
            self.session.rollback()
            logger.warning(f"Product {product_data['name']} already exists for date {product_data['featured_at']}")
            return None
        except Exception as e:
            self.session.rollback()
            logger.error(f"Error adding product: {e}")
            return None

    def add_products_batch(self, products_data):
        """
        Add multiple products to the database

        Args:
            products_data: List of dictionaries containing product information

        Returns:
            Number of products successfully added
        """
        success_count = 0
        for product_data in products_data:
            if self.add_product(product_data):
                success_count += 1

        logger.info(f"Added {success_count}/{len(products_data)} products")
        return success_count

    def get_products_by_date(self, date_str):
        """
        Get products for a specific date

        Args:
            date_str: Date string in YYYY-MM-DD format

        Returns:
            List of Product objects
        """
        try:
            products = self.session.query(Product).filter(
                Product.featured_at == date_str
            ).order_by(Product.rank).all()

            return products
        except Exception as e:
            logger.error(f"Error querying products: {e}")
            return []

    def get_latest_products(self, limit=10):
        """
        Get latest products

        Args:
            limit: Maximum number of products to return

        Returns:
            List of Product objects
        """
        try:
            products = self.session.query(Product).order_by(
                Product.featured_at.desc(),
                Product.rank
            ).limit(limit).all()

            return products
        except Exception as e:
            logger.error(f"Error querying latest products: {e}")
            return []

    def get_all_dates(self):
        """
        Get all unique dates with products

        Returns:
            List of date strings
        """
        try:
            dates = self.session.query(Product.featured_at).distinct().order_by(
                Product.featured_at.desc()
            ).all()

            return [date[0] for date in dates]
        except Exception as e:
            logger.error(f"Error querying dates: {e}")
            return []

    def close(self):
        """Close database connection"""
        if self.session:
            self.session.close()
            logger.info("Database connection closed")
