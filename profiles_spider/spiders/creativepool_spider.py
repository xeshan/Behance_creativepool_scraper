import scrapy
from profiles_spider.items import ProfileItem
from profiles_spider.utils import extract_emails, normalize_name
import re


class CreativepoolSpider(scrapy.Spider):
    name = "creativepool"
    allowed_domains = ["creativepool.com"]

    # Base URLs for both roles
    start_urls = [
        "https://creativepool.com/talent/list?skills=Video+Editing",
        "https://creativepool.com/talent/list?skills=Thumbnail+Design",
    ]

    custom_settings = {
        "FEED_FORMAT": "csv",
        "FEED_URI": "profiles_output_raw.csv",
        "FEED_EXPORT_ENCODING": "utf-8",
        "ROBOTSTXT_OBEY": False,
        "DOWNLOAD_DELAY": 1,
        "USER_AGENT": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/128.0.0.0 Safari/537.36"
        ),
    }

    # Common brand keywords to exclude
    invalid_keywords = [
        "studio", "media", "agency", "productions", "designs", "labs",
        "official", "channel", "team", "llc", "inc", "ltd", "pvt",
        "gmbh", "plc", "co", "company", "group", "the "
    ]

    def parse(self, response):
        role_type = "Video Editor" if "Video+Editing" in response.url else "Thumbnail Designer"

        profiles = response.css(".talent-list-item")

        for profile in profiles:
            name = profile.css(".talent-name::text").get()
            link = profile.css("a::attr(href)").get()

            if not name or not link:
                continue

            # Normalize full URL
            if link.startswith("/"):
                link = f"https://creativepool.com{link}"

            # Clean name and skip brand-like entries
            if any(re.search(rf"\b{kw}\b", name.lower()) for kw in self.invalid_keywords):
                continue

            yield {
                "name": name.strip(),
                "email": "",  # email not usually public, left blank
                "profile_link": link,
                "role_type": role_type,
            }

        # Handle pagination
        next_page = response.css("a.pagination-next::attr(href)").get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

