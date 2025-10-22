"""
Demo script with sample data to showcase the functionality
"""
import logging
from datetime import datetime, timedelta

from src.config import Config
from src.database import Database

# Setup logging
logging.basicConfig(
    level=Config.get_log_level(),
    format=Config.LOG_FORMAT,
    datefmt=Config.LOG_DATE_FORMAT
)

logger = logging.getLogger(__name__)


def generate_sample_data(date_str, count=10):
    """Generate sample product data for demo purposes"""
    sample_products = [
        {
            'name': 'AI Code Assistant Pro',
            'tagline': 'Your intelligent coding companion powered by advanced AI',
            'votes': 1247
        },
        {
            'name': 'CloudSync 3.0',
            'tagline': 'Seamlessly sync your files across all devices',
            'votes': 892
        },
        {
            'name': 'DesignFlow Studio',
            'tagline': 'Professional design tools for modern creators',
            'votes': 756
        },
        {
            'name': 'TaskMaster AI',
            'tagline': 'Smart task management with AI-powered prioritization',
            'votes': 634
        },
        {
            'name': 'DataViz Pro',
            'tagline': 'Beautiful data visualizations made simple',
            'votes': 521
        },
        {
            'name': 'SecureVault+',
            'tagline': 'Military-grade encryption for your sensitive data',
            'votes': 487
        },
        {
            'name': 'MeetingBot AI',
            'tagline': 'Automated meeting notes and action items',
            'votes': 423
        },
        {
            'name': 'CodeReview Assistant',
            'tagline': 'AI-powered code review and suggestions',
            'votes': 398
        },
        {
            'name': 'ProjectHub 2.0',
            'tagline': 'All-in-one project management platform',
            'votes': 367
        },
        {
            'name': 'WriterAI Plus',
            'tagline': 'AI writing assistant for content creators',
            'votes': 342
        }
    ]

    products = []
    for idx, product in enumerate(sample_products[:count], 1):
        products.append({
            'product_id': f'demo_{idx}_{date_str}',
            'name': product['name'],
            'tagline': product['tagline'],
            'description': f"This is a demo product showcasing the {product['name']} platform.",
            'votes': product['votes'],
            'url': f'https://www.producthunt.com/posts/demo-{idx}',
            'thumbnail_url': f'https://ph-files.imgix.net/demo-{idx}.png',
            'featured_at': date_str,
            'rank': idx
        })

    return products


def run_demo():
    """Run demonstration with sample data"""
    print("\n" + "=" * 60)
    print("Product Hunt Crawler - DEMO MODE")
    print("=" * 60)
    print("\nThis is a demonstration using sample data.")
    print("To use real data, please configure Product Hunt API credentials.")
    print("See API_SETUP_GUIDE.md for instructions.\n")

    # Initialize database
    logger.info("Initializing database...")
    db = Database('data/products_demo.db')

    try:
        # Generate sample data for today and yesterday
        today = datetime.now().strftime('%Y-%m-%d')
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')

        print(f"\nGenerating sample data for {today}...")
        today_products = generate_sample_data(today)
        count = db.add_products_batch(today_products)
        print(f"Added {count} products for {today}")

        print(f"\nGenerating sample data for {yesterday}...")
        yesterday_products = generate_sample_data(yesterday)
        count = db.add_products_batch(yesterday_products)
        print(f"Added {count} products for {yesterday}")

        # Display results
        print("\n" + "=" * 60)
        print(f"Top 10 Products - {today} (Sample Data)")
        print("=" * 60 + "\n")

        products = db.get_products_by_date(today)
        for product in products:
            print(f"{product.rank}. {product.name}")
            print(f"   {product.tagline}")
            print(f"   Votes: {product.votes} | URL: {product.url}")
            print()

        # Show statistics
        print("\n" + "=" * 60)
        print("Database Statistics")
        print("=" * 60 + "\n")

        dates = db.get_all_dates()
        print(f"Total dates with data: {len(dates)}")
        if dates:
            print(f"Latest date: {dates[0]}")
            print(f"Oldest date: {dates[-1]}")

        print("\n" + "=" * 60)
        print("Demo completed successfully!")
        print("=" * 60)
        print("\nTo use with real Product Hunt data:")
        print("1. Get API credentials from https://api.producthunt.com/v2/docs")
        print("2. Add credentials to .env file")
        print("3. Run: python main.py --once")
        print("\nFor detailed instructions, see API_SETUP_GUIDE.md\n")

    finally:
        db.close()


if __name__ == '__main__':
    run_demo()
