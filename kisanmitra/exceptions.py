"""
KisanMitra SDK માટે એક્સેપ્શન ક્લાસ
"""

class KisanMitraError(Exception):
    """બેઝ એક્સેપ્શન - બધી ભૂલો માટે"""
    pass

class AuthenticationError(KisanMitraError):
    """ઓથેન્ટિકેશન ભૂલ - લોગિન ન કર્યું હોય તો"""
    pass

class PermissionError(KisanMitraError):
    """પરવાનગી ભૂલ - આ ઓપરેશન માટે અધિકાર ન હોય તો"""
    pass

class NotFoundError(KisanMitraError):
    """રિસોર્સ ન મળે તો"""
    pass

class ValidationError(KisanMitraError):
    """ડેટા વેલિડેશન ભૂલ"""
    pass

class ConnectionError(KisanMitraError):
    """કનેક્શન ભૂલ - સર્વર સાથે જોડાણ ન થાય તો"""
    pass

class TimeoutError(KisanMitraError):
    """ટાઇમઆઉટ ભૂલ"""
    pass