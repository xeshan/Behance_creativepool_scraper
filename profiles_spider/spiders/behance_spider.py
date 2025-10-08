import scrapy
from profiles_spider.items import ProfileItem
from profiles_spider.utils import extract_emails, normalize_name

import re

class BehanceSpider(scrapy.Spider):
    name = "behance_spider"
    allowed_domains = ["behance.net"]
    custom_settings = {
        'DOWNLOAD_DELAY': 1.0,
        'CONCURRENT_REQUESTS_PER_DOMAIN': 2,
    }

    def __init__(self, role="Video Editor", *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.role = role

    def start_requests(self):
        seeds = [
            "https://www.behance.net/search?content=projects&sort=appreciations&time=all&search=video+editor",
            "https://www.behance.net/search?content=projects&sort=appreciations&time=all&search=thumbnail+design"
        ]
        for url in seeds:
            yield scrapy.Request(url, callback=self.parse_search)

    def parse_search(self, response):
        project_links = response.css('a.Project-cover::attr(href)').getall() or response.css('a::attr(href)').getall()
        for href in project_links:
            if not href:
                continue
            if href.startswith('/'):
                full = response.urljoin(href)
            else:
                full = href
            if 'behance.net' in full:
                yield scrapy.Request(full, callback=self.parse_project)

        next_page = response.css('a.Pagination-link::attr(href)').get()
        if next_page:
            yield response.follow(next_page, callback=self.parse_search)

    def parse_project(self, response):
        author = response.css('a.OwnerLink::attr(href)').get() or response.css('a::attr(href)').re_first(r'https://www.behance.net/[\w\-\.]+')
        if author:
            yield response.follow(author, callback=self.parse_profile)
        for a in response.css('a::attr(href)').getall():
            if a and re.search(r'https?://www.behance.net/[\w\-\.]+', a):
                yield response.follow(a, callback=self.parse_profile)

    def parse_profile(self, response):
        name = response.css('h1::text').get() or response.xpath('//meta[@property="og:title"]/@content').get()
        name = normalize_name(name)
        if not name:
            return
        emails = extract_emails(response.text)
        for href in response.css('a::attr(href)').getall():
            if href and 'mailto:' in href:
                parts = href.split(':',1)
                if len(parts) > 1:
                    emails.append(parts[1])
            if href and 'contact' in href.lower():
                yield response.follow(href, callback=self.parse_contact, meta={'parent': response.url, 'name': name})
        item = ProfileItem(name=name, email=emails[0] if emails else '', profile_link=response.url, role_type=self.role)
        yield item

    def parse_contact(self, response):
        parent = response.meta.get('parent')
        name = response.meta.get('name')
        emails = extract_emails(response.text)
        if emails:
            yield ProfileItem(name=name, email=emails[0], profile_link=parent, role_type=self.role)
