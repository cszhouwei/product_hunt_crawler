"""
Database models for Product Hunt products
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Product(Base):
    """Product Hunt product model"""
    __tablename__ = 'products'

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(String(100), nullable=False)
    name = Column(String(255), nullable=False)
    tagline = Column(String(500))
    description = Column(Text)
    votes = Column(Integer, default=0)
    url = Column(String(500))
    thumbnail_url = Column(String(500))
    featured_at = Column(String(20), nullable=False)  # Date in YYYY-MM-DD format
    rank = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Ensure product_id and featured_at combination is unique
    __table_args__ = (
        UniqueConstraint('product_id', 'featured_at', name='uix_product_date'),
    )

    def __repr__(self):
        return f"<Product(name='{self.name}', rank={self.rank}, featured_at='{self.featured_at}')>"

    def to_dict(self):
        """Convert model to dictionary"""
        return {
            'id': self.id,
            'product_id': self.product_id,
            'name': self.name,
            'tagline': self.tagline,
            'description': self.description,
            'votes': self.votes,
            'url': self.url,
            'thumbnail_url': self.thumbnail_url,
            'featured_at': self.featured_at,
            'rank': self.rank,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
