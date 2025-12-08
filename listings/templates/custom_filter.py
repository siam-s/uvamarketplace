import json
from django import template

register = template.Library()

@register.filter
def parse_json(value):
    """Parse JSON string into Python list"""
    if not value:
        return []
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return []