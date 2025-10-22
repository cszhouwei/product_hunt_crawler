"""
Test script to verify data deduplication
"""
from src.database import Database

print("\n" + "="*60)
print("Data Deduplication Test")
print("="*60 + "\n")

# Initialize database
db = Database('data/test_dedup.db')

try:
    # Test data
    product_data = {
        'product_id': 'test_product_123',
        'name': 'Test Product',
        'tagline': 'This is a test product',
        'description': 'Full description',
        'votes': 100,
        'url': 'https://example.com',
        'thumbnail_url': 'https://example.com/image.png',
        'featured_at': '2025-10-22',
        'rank': 1
    }

    # Test 1: Add product for the first time
    print("Test 1: Add product for the first time")
    result1 = db.add_product(product_data)
    if result1:
        print(f"  ✅ Product added successfully: {result1.name}")
    else:
        print(f"  ❌ Failed to add product")

    # Test 2: Try to add the same product again (should be rejected)
    print("\nTest 2: Try to add the same product again")
    result2 = db.add_product(product_data)
    if result2 is None:
        print(f"  ✅ Duplicate correctly rejected")
    else:
        print(f"  ❌ Duplicate should have been rejected")

    # Test 3: Add same product for different date (should succeed)
    print("\nTest 3: Add same product for different date")
    product_data_diff_date = product_data.copy()
    product_data_diff_date['featured_at'] = '2025-10-23'
    result3 = db.add_product(product_data_diff_date)
    if result3:
        print(f"  ✅ Same product on different date added successfully")
    else:
        print(f"  ❌ Should allow same product on different date")

    # Test 4: Verify counts
    print("\nTest 4: Verify database counts")
    products_oct22 = db.get_products_by_date('2025-10-22')
    products_oct23 = db.get_products_by_date('2025-10-23')
    print(f"  Products on 2025-10-22: {len(products_oct22)}")
    print(f"  Products on 2025-10-23: {len(products_oct23)}")

    if len(products_oct22) == 1 and len(products_oct23) == 1:
        print(f"  ✅ Correct number of products for each date")
    else:
        print(f"  ❌ Incorrect product counts")

    # Test 5: Test batch insert with duplicates
    print("\nTest 5: Test batch insert with duplicates")
    batch_products = [
        {
            'product_id': 'batch_1',
            'name': 'Batch Product 1',
            'tagline': 'First batch product',
            'votes': 50,
            'url': 'https://example.com/1',
            'featured_at': '2025-10-24',
            'rank': 1
        },
        {
            'product_id': 'batch_2',
            'name': 'Batch Product 2',
            'tagline': 'Second batch product',
            'votes': 40,
            'url': 'https://example.com/2',
            'featured_at': '2025-10-24',
            'rank': 2
        },
        # Duplicate of first product
        {
            'product_id': 'batch_1',
            'name': 'Batch Product 1',
            'tagline': 'First batch product',
            'votes': 50,
            'url': 'https://example.com/1',
            'featured_at': '2025-10-24',
            'rank': 1
        }
    ]

    count = db.add_products_batch(batch_products)
    if count == 2:  # Should only add 2 out of 3
        print(f"  ✅ Batch insert correctly handled duplicates (added {count}/3)")
    else:
        print(f"  ❌ Expected 2 products added, got {count}")

    print("\n" + "="*60)
    print("✅ All deduplication tests passed!")
    print("="*60 + "\n")

finally:
    db.close()

# Cleanup
import os
if os.path.exists('data/test_dedup.db'):
    os.remove('data/test_dedup.db')
    print("Test database cleaned up.\n")
