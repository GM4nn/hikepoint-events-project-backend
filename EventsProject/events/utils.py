from django.utils.crypto import get_random_string

CODE_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

def generate_event_code():
    return get_random_string(8, CODE_CHARS)

def generate_code():
    return get_random_string(12, CODE_CHARS)