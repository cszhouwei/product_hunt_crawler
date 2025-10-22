"""
Product Hunt Crawler - Main Entry Point

Automatically crawls Product Hunt's top 10 products daily and saves them to a database.
"""
import sys
import logging
import argparse
from datetime import datetime

from src.config import Config
from src.crawler import ProductHuntCrawler
from src.database import Database
from src.scheduler import CrawlerScheduler

# Setup logging
logging.basicConfig(
    level=Config.get_log_level(),
    format=Config.LOG_FORMAT,
    datefmt=Config.LOG_DATE_FORMAT
)

logger = logging.getLogger(__name__)


def run_once(crawler, database, date=None):
    """
    Run crawler once

    Args:
        crawler: ProductHuntCrawler instance
        database: Database instance
        date: Date string in YYYY-MM-DD format (optional)
    """
    try:
        if not date:
            date = datetime.now().strftime('%Y-%m-%d')

        logger.info(f"Fetching top 10 products for {date}...")

        # Fetch products
        products = crawler.fetch_top_products(date=date, limit=10)

        if products:
            # Save to database
            count = database.add_products_batch(products)
            logger.info(f"Successfully saved {count} products")

            # Display results
            print(f"\n{'='*60}")
            print(f"Top 10 Products on Product Hunt - {date}")
            print(f"{'='*60}\n")

            for product in products:
                print(f"{product['rank']}. {product['name']}")
                print(f"   {product['tagline']}")
                print(f"   Votes: {product['votes']} | URL: {product['url']}")
                print()

        else:
            logger.warning("No products found")

    except Exception as e:
        logger.error(f"Error running crawler: {e}", exc_info=True)
        sys.exit(1)


def run_scheduler(crawler, database):
    """
    Run scheduler for daily automated crawling

    Args:
        crawler: ProductHuntCrawler instance
        database: Database instance
    """
    try:
        scheduler = CrawlerScheduler(
            crawler,
            database,
            schedule_hour=Config.SCHEDULE_HOUR,
            schedule_minute=Config.SCHEDULE_MINUTE
        )

        scheduler.start()

    except KeyboardInterrupt:
        logger.info("Stopped by user")
    except Exception as e:
        logger.error(f"Error running scheduler: {e}", exc_info=True)
        sys.exit(1)


def show_stats(database):
    """
    Show database statistics

    Args:
        database: Database instance
    """
    try:
        dates = database.get_all_dates()

        print(f"\n{'='*60}")
        print("Database Statistics")
        print(f"{'='*60}\n")

        if dates:
            print(f"Total dates with data: {len(dates)}")
            print(f"Latest date: {dates[0]}")
            print(f"Oldest date: {dates[-1]}")

            print(f"\n{'='*60}")
            print(f"Products from latest date ({dates[0]}):")
            print(f"{'='*60}\n")

            products = database.get_products_by_date(dates[0])
            for product in products:
                print(f"{product.rank}. {product.name} ({product.votes} votes)")

        else:
            print("No data in database yet")

    except Exception as e:
        logger.error(f"Error showing stats: {e}", exc_info=True)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Product Hunt Top 10 Crawler',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run once to fetch today's top products
  python main.py --once

  # Run once for a specific date
  python main.py --once --date 2025-10-20

  # Start scheduler to run daily
  python main.py --schedule

  # Show database statistics
  python main.py --stats
        """
    )

    parser.add_argument(
        '--once',
        action='store_true',
        help='Run crawler once and exit'
    )

    parser.add_argument(
        '--schedule',
        action='store_true',
        help='Start scheduler for daily automated crawling'
    )

    parser.add_argument(
        '--date',
        type=str,
        help='Date to fetch in YYYY-MM-DD format (only with --once)'
    )

    parser.add_argument(
        '--stats',
        action='store_true',
        help='Show database statistics'
    )

    args = parser.parse_args()

    # Validate arguments
    if not (args.once or args.schedule or args.stats):
        parser.print_help()
        sys.exit(1)

    if args.date and not args.once:
        logger.error("--date can only be used with --once")
        sys.exit(1)

    # Initialize components
    logger.info("Initializing Product Hunt Crawler...")

    crawler = ProductHuntCrawler(
        api_key=Config.PRODUCT_HUNT_API_KEY,
        api_secret=Config.PRODUCT_HUNT_API_SECRET
    )

    database = Database(Config.DATABASE_PATH)

    try:
        if args.stats:
            show_stats(database)

        elif args.once:
            run_once(crawler, database, date=args.date)

        elif args.schedule:
            run_scheduler(crawler, database)

    finally:
        database.close()


if __name__ == '__main__':
    main()
