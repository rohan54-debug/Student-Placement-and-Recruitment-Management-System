def notification_count(request):
    """Makes 'unread_count' available in every template (for the navbar badge)."""
    if request.user.is_authenticated:
        return {"unread_count": request.user.notifications.filter(is_read=False).count()}
    return {"unread_count": 0}
