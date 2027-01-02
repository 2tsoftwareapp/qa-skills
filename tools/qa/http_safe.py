"""An HTTP opener that never follows redirects. Shared by api_check.py and send_bug.py."""
import urllib.request

VERSION = "2.10.0"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Report 3xx as the response: following it hides the status and resends Authorization to the new host."""

    def redirect_request(self, *args):
        return None


OPENER = urllib.request.build_opener(NoRedirect)
