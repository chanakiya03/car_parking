import os
import sys
import django

try:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_parking.settings')
    django.setup()
    print("Django setup successful")
    
    from django.urls import get_resolver
    
    def list_urls(lis, prefix=''):
        for entry in lis:
            if hasattr(entry, 'url_patterns'):
                list_urls(entry.url_patterns, prefix + str(entry.pattern))
            else:
                print(f"{prefix}{str(entry.pattern)}")

    resolver = get_resolver()
    list_urls(resolver.url_patterns)
    print("URL listing complete")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
