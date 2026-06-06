from django.core.cache import cache


def clear_dashboard_stats(user_id: int):
    cache.delete(f"dashboard_stats:{user_id}")
