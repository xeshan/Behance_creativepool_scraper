import pandas as pd
import requests
from profiles_spider.utils import valid_email_syntax, is_brand_name

RAW = 'profiles_output_raw.csv'
OUT = 'profiles_final.csv'

try:
    df = pd.read_csv(RAW)
except FileNotFoundError:
    print(f'Raw file {RAW} not found. Run spiders first to produce profiles_output_raw.csv')
    raise SystemExit(1)

print('Raw rows:', len(df))

df['name'] = df['name'].astype(str).str.strip()
df['email'] = df['email'].astype(str).str.strip().replace({'nan':''})
df['profile_link'] = df['profile_link'].astype(str).str.strip()

df = df[~df['name'].apply(is_brand_name)]

placeholders = {'test@test.com','example@example.com','user@example.com','admin@admin.com'}
df['email'] = df['email'].apply(lambda e: '' if str(e).lower() in placeholders else e)

df['email'] = df['email'].apply(lambda e: e if valid_email_syntax(e) else '')

def url_ok(u):
    try:
        r = requests.head(u, timeout=8, allow_redirects=True)
        return r.status_code == 200
    except:
        return False

df['url_ok'] = df['profile_link'].apply(url_ok)
df = df[df['url_ok']]

df = df.sort_values(by=['email','name'], ascending=[False, True])
df = df.drop_duplicates(subset=['email'], keep='first')
df = df.drop_duplicates(subset=['profile_link'], keep='first')

df['role_type'] = df['role_type'].apply(lambda r: 'Video Editor' if 'video' in str(r).lower() else ('Thumbnail Designer' if 'thumb' in str(r).lower() else r))
df = df[df['role_type'].isin(['Video Editor','Thumbnail Designer'])]

out = df[['name','email','profile_link','role_type']]
out.to_csv(OUT, index=False)
print('Final rows:', len(out))
