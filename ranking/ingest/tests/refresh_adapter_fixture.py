"""Hermetic runtime child process, never included in the ingest image."""
import time

def collect(brand, fetch, previous):
    urls = fetch.order_urls(['https://official.example/one', 'https://official.example/two'])
    fetch(urls[0])
    if brand == 'deadline':
        time.sleep(10)
    return {'rows': [], 'milk': [], 'observations': [{'kind': 'parsed', 'quote': 'official menu'}], 'status': 'review', 'details': {'order': urls, 'previousCount': len(previous)}}
