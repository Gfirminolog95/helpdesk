from django import template

register = template.Library()

@register.filter
def pluck(queryset, campo):
    return [getattr(obj, campo) for obj in queryset]
