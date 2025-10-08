import csv
from urllib.parse import urlparse
from .utils import is_brand_name, valid_email_syntax, PLACEHOLDER_EMAILS

OUTPUT_CSV = 'profiles_output_raw.csv'
SEEN = set()

class ValidateAndSavePipeline:
    def open_spider(self, spider):
        self.file = open(OUTPUT_CSV, 'w', newline='', encoding='utf-8')
        self.writer = csv.writer(self.file)
        self.writer.writerow(['name','email','profile_link','role_type'])

    def process_item(self, item, spider):
        name = item.get('name') or ''
        email = item.get('email') or ''
        profile_link = item.get('profile_link') or ''
        role_type = item.get('role_type') or getattr(spider, 'role', '')

        if not profile_link:
            return item

        try:
            parsed = urlparse(profile_link)
            if not parsed.scheme:
                profile_link = 'https://' + profile_link
        except Exception:
            return item

        if email and not valid_email_syntax(email):
            email = ''

        if email and email.lower() in PLACEHOLDER_EMAILS:
            email = ''

        if is_brand_name(name):
            return item

        dedupe_key = (email.lower() if email else '') or profile_link.lower()
        if dedupe_key in SEEN:
            return item
        SEEN.add(dedupe_key)

        if name and profile_link:
            self.writer.writerow([name, email, profile_link, role_type])
        return item

    def close_spider(self, spider):
        self.file.close()
