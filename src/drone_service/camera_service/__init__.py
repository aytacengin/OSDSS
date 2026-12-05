"""Read-only Air camera service helpers extracted from the desktop reference.

These functions identify camera serials. They do not repair error 10016, open a
connection, select a physical device, change service mode, or write an image.
The caller must supply an already-open connection to the intended aircraft.
"""

from . import air2, air2s
from .transport import CameraReadTransport

__all__ = ["air2", "air2s", "CameraReadTransport"]
