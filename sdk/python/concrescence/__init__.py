# Copyright (c) 2026 Concrescence. SPDX-License-Identifier: MIT (this client code only, not the data it returns).
"""Client for the Concrescence API. Standard library only.

    from concrescence import Client
    atlas = Client()
    hits = atlas.search("cve-2024-3094")["results"]
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request

from ._generated import Generated

__all__ = ["Client", "APIError"]
DEFAULT_BASE = "https://concrescence.si"


class APIError(Exception):
    def __init__(self, status, code, message):
        super().__init__(f"{status} {code}: {message}")
        self.status, self.code, self.message = status, code, message


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    # urllib would carry the Authorization header to another host.
    def redirect_request(self, *args, **kwargs):
        return None


class Client(Generated):
    def __init__(self, base_url=DEFAULT_BASE, api_key=None, timeout=20):
        parts = urllib.parse.urlsplit(base_url)
        if parts.scheme != "https" and not (parts.scheme == "http" and parts.hostname in ("127.0.0.1", "localhost", "::1")):
            raise ValueError("base_url must use https")
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key or os.environ.get("CONCRESCENCE_API_KEY")
        self.timeout = timeout
        self._opener = urllib.request.build_opener(_NoRedirect)

    def _open(self, path, params=None, data=None):
        query = urllib.parse.urlencode({k: v for k, v in (params or {}).items() if v is not None})
        url = f"{self.base_url}{path}" + (f"?{query}" if query else "")
        headers = {"Accept": "application/json", "User-Agent": "atlas-data-client/1.0"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        if data is not None:
            data = json.dumps(data).encode()
            headers["Content-Type"] = "application/json"
        try:
            return self._opener.open(urllib.request.Request(url, data=data, headers=headers), timeout=self.timeout)
        except urllib.error.HTTPError as error:
            try:
                detail = json.load(error)["error"]
            except Exception:
                detail = {"code": "http", "message": error.reason}
            raise APIError(error.code, detail.get("code"), detail.get("message")) from None

    def _json(self, *args, **kwargs):
        with self._open(*args, **kwargs) as response:
            return json.load(response)

    @staticmethod
    def _part(value):
        return urllib.parse.quote(str(value), safe="")

    def _rows(self, dataset_id, filters, **query):
        return self._json("/api/v1/datasets/%s/rows" % self._part(dataset_id), dict(filters or {}, **query))

    def dataset_file(self, dataset_id, format, path):
        """Stream a whole dataset from its static file to `path`. No API key is sent there."""
        url = next((f["url"] for f in self.dataset(dataset_id)["files"] if f["format"] == format), None)
        if not url:
            raise APIError(404, "not_found", "No %s file." % format)
        parts = urllib.parse.urlsplit(url)
        if parts.scheme != "https" and not (parts.scheme == "http" and parts.hostname in ("127.0.0.1", "localhost", "::1")):
            raise APIError(400, "bad_url", "The file URL is not https.")
        request = urllib.request.Request(url, headers={"User-Agent": "atlas-data-client/1.0"})
        with self._opener.open(request, timeout=self.timeout) as response, open(path, "wb") as out:
            while chunk := response.read(65536):
                out.write(chunk)
        return path

    def search(self, q, type=None, limit=None):
        return self._json("/api/v1/search", {"q": q, "type": type, "limit": limit})

    def record(self, record_id):
        return self._json("/api/v1/records/" + urllib.parse.quote(record_id, safe=""))

    def catalog(self):
        return self._json("/api/v1/catalog")

    def datasets(self):
        return self._json("/api/v1/datasets")["datasets"]

    def dataset(self, dataset_id):
        return self._json("/api/v1/datasets/" + urllib.parse.quote(dataset_id, safe=""))

    def entities(self, q=None, id=None, type=None, start=None, to=None, state=None, technology=None, limit=None, has=None, sort=None):
        """Resolved real-world entities. Give q to search, id for one, start and to for routes, or state (with technology).
        Joins marked name_candidate are not confirmed identity."""
        return self._json("/api/v1/entities", {"q": q, "id": id, "type": type, "from": start, "to": to, "state": state, "technology": technology, "limit": limit, "has": has, "sort": sort})

    def listings(self):
        return self._json("/api/v1/listings")["listings"]

    def federated(self, source, q):
        return self._json("/api/v1/federated", {"source": source, "q": q})

    def checkout(self, listing_id):
        """Returns a hosted checkout URL. A person opens it and pays."""
        return self._json("/api/v1/checkout", data={"listing": listing_id})

    def files(self, listing_id):
        return self._json("/api/v1/account/downloads/" + urllib.parse.quote(listing_id, safe=""))["files"]

    def download(self, listing_id, name, path):
        """Stream one purchased file to `path`. Needs an API key from your account."""
        url = "/api/v1/account/downloads/%s/%s" % (urllib.parse.quote(listing_id, safe=""), urllib.parse.quote(name, safe=""))
        with self._open(url) as response, open(path, "wb") as out:
            while chunk := response.read(65536):
                out.write(chunk)
        return path
