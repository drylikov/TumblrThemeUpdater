#!/usr/bin/env python3
"""Update a Tumblr blog theme from a locally stored HTML file."""

import argparse
import http.cookiejar
import os
import re
import sys
import urllib.parse
import urllib.request

from multipart import Multipart


class RedirectHandler(urllib.request.HTTPRedirectHandler):
    def http_error_302(self, req, fp, code, msg, headers):
        result = super().http_error_302(req, fp, code, msg, headers)
        result.status = code
        return result


def update_theme(email, password, blog_name, file_path):
    cookie_jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(
        RedirectHandler(),
        urllib.request.HTTPHandler(debuglevel=0),
        urllib.request.HTTPCookieProcessor(cookie_jar),
    )
    urllib.request.install_opener(opener)

    login_url = "https://www.tumblr.com/login"
    login_data = urllib.parse.urlencode(
        {"email": email, "password": password}
    ).encode("utf-8")
    urllib.request.urlopen(urllib.request.Request(login_url, data=login_data)).read()

    customize_url = f"https://www.tumblr.com/customize/{urllib.parse.quote(blog_name)}"
    custom_html = urllib.request.urlopen(customize_url).read().decode("utf-8", errors="replace")

    match = re.search(r'form_key.*?value="(.*?)"', custom_html)
    if not match:
        raise RuntimeError("Could not find form_key on Tumblr customize page.")
    form_key = match.group(1)

    with open(file_path, "r", encoding="utf-8") as theme_file:
        theme_html = theme_file.read()

    form = Multipart()
    form.field("edit_tumblelog[custom_theme]", theme_html)
    form.field("form_key", form_key)
    content_type, body = form.get()

    request = urllib.request.Request(
        url=customize_url,
        headers={
            "Content-Type": content_type,
            "User-Agent": "Mozilla/5.0 (compatible; TumblrThemeUpdater/1.0)",
            "Connection": "keep-alive",
        },
        data=body.encode("utf-8"),
    )
    urllib.request.urlopen(request).read()


def main():
    parser = argparse.ArgumentParser(
        description="Update a Tumblr theme from a locally stored HTML file."
    )
    parser.add_argument("-e", "--email", required=True, help="Tumblr account email")
    parser.add_argument("-p", "--passwd", required=True, help="Tumblr account password")
    parser.add_argument("-b", "--blog", required=True, help="Tumblr blog name")
    parser.add_argument("-f", "--file", required=True, dest="file_path", help="Path to HTML theme file")
    args = parser.parse_args()

    if not os.path.exists(args.file_path):
        print(f"File doesn't exist: {args.file_path}", file=sys.stderr)
        sys.exit(1)

    update_theme(args.email, args.passwd, args.blog, args.file_path)
    print("done")


if __name__ == "__main__":
    main()
