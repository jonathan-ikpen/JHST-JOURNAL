from django.conf import settings
from django.core.files.storage import FileSystemStorage


def private_storage():
    """Storage outside MEDIA_ROOT; files are only reachable through a permission-checked view."""
    return FileSystemStorage(location=settings.PRIVATE_MEDIA_ROOT)
