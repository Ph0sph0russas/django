
import datetime

from rest_framework.permissions import BasePermission


class TotpRequired(BasePermission):
    message="Вы не прошли двойную аутентификацию"
    def has_permission(self, request, view):
        totp_timeout=request.session['totp_timeout']
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in ('GET', 'HEAD', 'OPTIONS', 'DELETE'):
            return True
        if totp_timeout< datetime.datetime.now().timestamp():
            return False
        return bool(request.user and request.session.get('totp_activated', False))