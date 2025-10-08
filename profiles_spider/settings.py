BOT_NAME = "profiles_spider"
SPIDER_MODULES = ["profiles_spider.spiders"]
NEWSPIDER_MODULE = "profiles_spider.spiders"

ROBOTSTXT_OBEY = True
DOWNLOAD_DELAY = 1.0
CONCURRENT_REQUESTS_PER_DOMAIN = 2
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1.0
AUTOTHROTTLE_MAX_DELAY = 10.0

ITEM_PIPELINES = {
    "profiles_spider.pipelines.ValidateAndSavePipeline": 300,
}
