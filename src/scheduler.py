"""
Scheduler for automated daily crawling
"""
import logging
import time
from datetime import datetime
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

logger = logging.getLogger(__name__)


class CrawlerScheduler:
    """Scheduler for running crawler at specified times"""

    def __init__(self, crawler, database, schedule_hour=9, schedule_minute=0):
        """
        Initialize scheduler

        Args:
            crawler: ProductHuntCrawler instance
            database: Database instance
            schedule_hour: Hour to run (0-23)
            schedule_minute: Minute to run (0-59)
        """
        self.crawler = crawler
        self.database = database
        self.schedule_hour = schedule_hour
        self.schedule_minute = schedule_minute
        self.scheduler = BlockingScheduler()

    def crawl_and_save(self):
        """Crawl products and save to database"""
        try:
            logger.info("=" * 60)
            logger.info(f"Starting scheduled crawl at {datetime.now()}")

            # Fetch top 10 products
            products = self.crawler.fetch_top_products(limit=10)

            if products:
                # Save to database
                count = self.database.add_products_batch(products)
                logger.info(f"Successfully saved {count} products to database")

                # Log product names
                for product in products:
                    logger.info(f"  {product['rank']}. {product['name']} ({product['votes']} votes)")
            else:
                logger.warning("No products fetched")

            logger.info(f"Scheduled crawl completed at {datetime.now()}")
            logger.info("=" * 60)

        except Exception as e:
            logger.error(f"Error during scheduled crawl: {e}", exc_info=True)

    def start(self):
        """Start the scheduler"""
        try:
            # Add job to run daily at specified time
            self.scheduler.add_job(
                self.crawl_and_save,
                trigger=CronTrigger(hour=self.schedule_hour, minute=self.schedule_minute),
                id='daily_crawl',
                name='Daily Product Hunt Crawler',
                replace_existing=True
            )

            logger.info(f"Scheduler started. Will run daily at {self.schedule_hour:02d}:{self.schedule_minute:02d}")
            logger.info("Press Ctrl+C to exit")

            # Run once immediately on start
            logger.info("Running initial crawl...")
            self.crawl_and_save()

            # Start scheduler
            self.scheduler.start()

        except (KeyboardInterrupt, SystemExit):
            logger.info("Scheduler stopped by user")
            self.shutdown()

    def shutdown(self):
        """Shutdown scheduler"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Scheduler shut down")
