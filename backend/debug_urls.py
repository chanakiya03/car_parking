import os
import django
from django.urls import get_resolver

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_parking.settings')
django.setup()

def show_urls(url_patterns, prefix=''):
    for pattern in url_patterns:
        if hasattr(pattern, 'url_patterns'):
            show_urls(pattern.url_patterns, prefix + pattern.pattern.regex.pattern.replace('^', ''))
        else:
            print(f"{prefix}{pattern.pattern.regex.pattern.replace('^', '')} -> {pattern.callback}")

if __name__ == "__main__":
    resolver = get_resolver()
    print("Registered URL Patterns:")
    show_urls(resolver.url_patterns)
