from django import template
from datetime import datetime, date

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Get an item from a dictionary."""
    if isinstance(key, date):
        key = key.isoformat()
    return dictionary.get(key)

@register.filter
def make_date(value, year):
    """Create a date object from day, month, and year."""
    try:
        return date(int(year), int(value), 1)
    except (ValueError, TypeError):
        return None