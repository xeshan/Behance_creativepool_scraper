import re

EMAIL_REGEX = re.compile(r'[\w\.-]+@[\w\.-]+\.\w+', re.I)

BRAND_WORDS = [
    "Studio", "Media", "Agency", "Productions", "Designs", "Labs",
    "Official", "Channel", "Team", "LLC", "Inc", "Ltd", "Pvt", "GmbH",
    "PLC", "Co", "Company", "Group"
]
BRAND_RE = re.compile(r'\b(?:' + '|'.join([bw for bw in BRAND_WORDS]) + r')\b', re.I)

PLACEHOLDER_EMAILS = {'test@test.com','example@example.com','user@example.com','admin@admin.com'}

def extract_emails(text):
    if not text:
        return []
    return list(set([m.group(0) for m in EMAIL_REGEX.finditer(text)]))

def is_brand_name(name):
    if not name: return True
    if BRAND_RE.search(name):
        return True
    if name.strip().lower().startswith('the '):
        return True
    if len(name.strip()) < 3:
        return True
    return False

def normalize_name(name):
    if not name: return None
    return ' '.join(name.split()).strip()

def valid_email_syntax(email):
    return bool(EMAIL_REGEX.fullmatch(email or ''))
