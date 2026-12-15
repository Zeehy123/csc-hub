"""Fetch a web page safely (server-side request forgery protection)."""
import ipaddress
import socket
from urllib.parse import urljoin, urlparse

import requests

from .extract import ExtractError, from_pdf, html_to_text

MAX_BYTES = 3_000_000
MAX_REDIRECTS = 3
UA = 'CSCHub/1.0 (student study tool)'


def _assert_public(host: str):
    """Reject hosts that resolve to private, loopback or otherwise internal addresses."""
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror:
        raise ExtractError('That web address could not be found.')
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast
                or ip.is_reserved or ip.is_unspecified):
            raise ExtractError('That address is not allowed.')


def safe_fetch(url: str):
    """Download up to MAX_BYTES from a public http(s) URL. Returns (bytes, content_type)."""
    for _ in range(MAX_REDIRECTS + 1):
        parsed = urlparse(url)
        if parsed.scheme not in ('http', 'https') or not parsed.hostname:
            raise ExtractError('Enter a full web address starting with http:// or https://')
        if parsed.port not in (None, 80, 443):
            raise ExtractError('That address is not allowed.')
        _assert_public(parsed.hostname)
        try:
            r = requests.get(url, timeout=10, stream=True, allow_redirects=False, headers={'User-Agent': UA})
        except requests.RequestException:
            raise ExtractError('Could not open that link. Check the address and try again.')
        if r.is_redirect or r.status_code in (301, 302, 303, 307, 308):
            url = urljoin(url, r.headers.get('Location', ''))
            r.close()
            continue
        if r.status_code >= 400:
            r.close()
            raise ExtractError(f'That page could not be opened (error {r.status_code}). It may need a login.')
        chunks, size = [], 0
        for chunk in r.iter_content(65536):
            size += len(chunk)
            if size > MAX_BYTES:
                break
            chunks.append(chunk)
        ctype = r.headers.get('Content-Type', '').split(';')[0].strip().lower()
        r.close()
        return b''.join(chunks), ctype
    raise ExtractError('That link redirects too many times.')


def fetch_link_text(url: str):
    """Return (title, text) for a link, or raise ExtractError with a friendly message."""
    url = (url or '').strip()
    parsed = urlparse(url)
    host = (parsed.hostname or '').lower()
    if host.endswith('youtube.com') or host == 'youtu.be':
        raise ExtractError("YouTube pages have no readable text. Paste the video's transcript or your own notes as text instead.")
    if host in ('drive.google.com', 'docs.google.com'):
        raise ExtractError("Google Drive and Docs links need a login, so they can't be read. Download the file and upload it, or paste the text.")

    body, ctype = safe_fetch(url)
    if 'pdf' in ctype or parsed.path.lower().endswith('.pdf'):
        return (parsed.path.rsplit('/', 1)[-1] or url), from_pdf(body)
    if ctype in ('text/plain', 'text/markdown'):
        return url, body.decode('utf-8', errors='replace')
    if 'html' in ctype or ctype == '':
        return html_to_text(body)
    raise ExtractError('That link is not a web page or PDF that I can read.')
