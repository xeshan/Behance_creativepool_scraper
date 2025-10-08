# Profiles Scraper (Behance + Creativepool)
Ready-to-run Scrapy project that scrapes public profile pages from Behance and Creativepool to extract:
- name
- email (if publicly available)
- profile_link
- role_type ("Video Editor" or "Thumbnail Designer")

## Requirements
- Python 3.9+
- Install dependencies:
  
  pip install -r requirements.txt

## How to run (examples)
scrapy runspider profiles_spider/spiders/behance_spider.py -o output_behance_raw.csv -a role="Video Editor"
scrapy runspider profiles_spider/spiders/creativepool_spider.py -o output_creativepool_raw.csv -a role="Video Editor"

Change role to "Thumbnail Designer" to target thumbnails.

After scraping:
python clean_and_validate.py
Outputs: profiles_final.csv
