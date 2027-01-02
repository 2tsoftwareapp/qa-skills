"""Mask secrets and personal data in text. Shared by the evidence, API, HAR and bug scripts."""
import re

VERSION = "2.10.0"

SECRET_KEY = r"(?:authorization|cookie|set-cookie|password|passwd|pwd|secret|token|api[_-]?key|access[_-]?token|refresh[_-]?token|client[_-]?secret|session(?:[_-]?id)?)"


def card(match):
    """Mask only digit runs that pass the Luhn check, so that timestamps and IDs survive."""
    digits = [int(c) for c in match.group(0) if c.isdigit()][::-1]
    total = sum(digits[0::2]) + sum(sum(divmod(2 * d, 10)) for d in digits[1::2])
    return "***" if total % 10 == 0 else match.group(0)


PATTERNS = [
    # JSON escaped inside a string, as in HAR request bodies: \"password\": \"x\"
    (re.compile(r'(\\"[\w-]*%s\\"\s*:\s*)\\"(?:[^"\\]|\\[^"])*\\"' % SECRET_KEY, re.I), r'\1\\"***\\"'),
    # JSON and HAR: "password": "x", and HAR {"name": "Authorization", "value": "x"}
    (re.compile(r'("[\w-]*%s"\s*:\s*)"(?:[^"\\]|\\.)*"' % SECRET_KEY, re.I), r'\1"***"'),
    (re.compile(r'("name"\s*:\s*"%s"\s*,\s*"value"\s*:\s*)"(?:[^"\\]|\\.)*"' % SECRET_KEY, re.I), r'\1"***"'),
    # XML and SOAP: <password>x</password>, <ns:token type="a">x</ns:token>
    (re.compile(r"(<(?:[\w-]+:)?[\w-]*%s(?:\s[^<>]*)?(?<!/)>)[^<]+(?=</)" % SECRET_KEY, re.I), r"\1***"),
    # Headers and logs: Authorization: Bearer x, Cookie: a=1; b=2
    (re.compile(r"^([ \t>]*(?:authorization|cookie|set-cookie|x-api-key)[ \t]*:[ \t]*).+$", re.I | re.M), r"\1***"),
    (re.compile(r"\b(Bearer|Basic)\s+[A-Za-z0-9._~+/=-]{8,}"), r"\1 ***"),
    # "password: x" in notes and bug reports. The value needs a digit or symbol, so "password: required" stays.
    (re.compile(r"(\b(?:password|passwd|pwd|secret|token|api[_-]?key|mật khẩu)[ \t]*:[ \t]*)"
                r"(?=[^\s\"',;]*[\d!@#$%^&+=])(?!\*\*\*)[^\s\"',;]{4,}", re.I), r"\1***"),
    # key=value in URLs, forms and logs
    (re.compile(r"(\b[\w-]*%s=)[^&\s\"';,]+" % SECRET_KEY, re.I), r"\1***"),
    # user:password@host in connection strings
    (re.compile(r"(\b[a-z][a-z0-9+.-]*://[^/\s:@]+:)[^@\s/]+@", re.I), r"\1***@"),
    (re.compile(r"\beyJ[\w-]+\.[\w-]+\.[\w-]+"), "***"),
    (re.compile(r"\b(\w)[\w.+-]*@([\w-]+\.[\w.-]+)"), r"\1***@\2"),
    (re.compile(r"(?<![\w-])(?:\d[ -]?){13,19}(?![\w-])"), card),
    (re.compile(r"(?<![\w+])(?:\+84|0)\d{9}(?!\w)"), "***"),
]


def mask(text):
    for pattern, replacement in PATTERNS:
        text = pattern.sub(replacement, text)
    return text
