#!/usr/bin/env python3
"""
Classes for encoding multipart/form-data requests using the Python standard library.

Original author: Stacy Prowell (http://stacyprowell.com)
"""

import mimetypes


class Part:
    """Represents a single field or file part in a multipart/form-data body."""

    BOUNDARY = "---------------------------89322229629855"
    CRLF = "\r\n"
    CONTENT_TYPE = "Content-Type"
    CONTENT_DISPOSITION = "Content-Disposition"
    DEFAULT_CONTENT_TYPE = "application/octet-stream"

    def __init__(self, name, filename, body, headers=None):
        self._headers = dict(headers) if headers else {}
        self._name = name
        self._filename = filename
        self._body = body

        if self._filename is None:
            self._headers[self.CONTENT_DISPOSITION] = f'form-data; name="{self._name}"'
            self._headers.setdefault(self.CONTENT_TYPE, self.DEFAULT_CONTENT_TYPE)
        else:
            self._headers[self.CONTENT_DISPOSITION] = (
                f'form-data; name="{self._name}"; filename="{self._filename}"'
            )
            self._headers.setdefault(
                self.CONTENT_TYPE,
                mimetypes.guess_type(self._filename)[0] or self.DEFAULT_CONTENT_TYPE,
            )

    def get(self):
        lines = [f"--{self.BOUNDARY}"]
        for key, val in self._headers.items():
            lines.append(f"{key}: {val}")
        lines.append("")
        lines.append(self._body)
        return lines


class Multipart:
    """Encapsulates multipart/form-data fields and file uploads."""

    def __init__(self):
        self.parts = []

    def field(self, name, value, headers=None):
        self.parts.append(Part(name, None, value, headers))

    def file(self, name, filename, value, headers=None):
        self.parts.append(Part(name, filename, value, headers))

    def get(self):
        lines = []
        for part in self.parts:
            lines.extend(part.get())
        lines.append(f"--{Part.BOUNDARY}--")
        lines.append("")
        content_type = f"multipart/form-data; boundary={Part.BOUNDARY}"
        return content_type, Part.CRLF.join(lines)
