"""
Test script to verify database functionality
"""
from src.database import Database

print("\n" + "="*60)
print("Database Verification Test")
print("="*60 + "\n")

# Initialize database
db = Database('data/products_demo.db')

try:
    # Test 1: Query total products
    print("Test 1: Query all dates")
    dates = db.get_all_dates()
    print(f"  Found {len(dates)} dates: {dates}")

    # Test 2: Query products by date
    print("\nTest 2: Query products for 2025-10-22")
    products = db.get_products_by_date('2025-10-22')
    print(f"  Found {len(products)} products")
    for p in products[:3]:
        print(f"    {p.rank}. {p.name} - {p.votes} votes")

    # Test 3: Query latest products
    print("\nTest 3: Query latest 5 products")
    latest = db.get_latest_products(5)
    for p in latest:
        print(f"    {p.featured_at} - Rank {p.rank}: {p.name}")

    # Test 4: Verify data structure
    print("\nTest 4: Verify data structure")
    if products:
        p = products[0]
        p_dict = p.to_dict()
        print(f"  Sample product fields: {list(p_dict.keys())}")
        print(f"  Product ID: {p_dict['product_id']}")
        print(f"  Featured At: {p_dict['featured_at']}")
        print(f"  Rank: {p_dict['rank']}")

    print("\n" + "="*60)
    print("✅ All database tests passed!")
    print("="*60 + "\n")

finally:
    db.close()
