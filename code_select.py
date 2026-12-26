#!/usr/bin/env python3

import os
import re
import sys
from html.parser import HTMLParser
try:
    import pyperclip
except ImportError:
    try:
        import pyclip as pyperclip
    except ImportError:
        PYPERCLIP = False
    else:
        PYPERCLIP = True
else:
    PYPERCLIP = True


def text_with_line_breaks(html):
    parts = []
    parser = HTMLParser()
    parser.handle_data = parts.append
    parser.handle_starttag = lambda tag, attrs: parts.append(
        "\n" if tag == "br" else ""
    )
    parser.feed(html)
    parser.close()
    return "".join(parts)


def send_command_to_qute(command):
    with open(os.environ.get("QUTE_FIFO"), "w") as f:
        f.write(command)


def main():
    delimiter = sys.argv[1] if len(sys.argv) > 1 else ";"
    # For info on qute environment vairables, see
    # https://github.com/qutebrowser/qutebrowser/blob/master/doc/userscripts.asciidoc
    code_text = os.environ["QUTE_SELECTED_TEXT"]
    if "\n" not in code_text.strip():
        # some pages separate lines with <br>
        code_text = text_with_line_breaks(os.environ["QUTE_SELECTED_HTML"])
        code_text = code_text.rstrip("\n")
    # pages use non-breaking spaces, which would break pasted code
    code_text = code_text.replace("\xa0", " ")
    re_remove_dollars = re.compile(r"^(\$ )", re.MULTILINE)
    code_text = re.sub(re_remove_dollars, '', code_text)
    if PYPERCLIP:
        pyperclip.copy(code_text)
        send_command_to_qute(
            "message-info 'copied to clipboard: {info}{suffix}'".format(
                info=code_text.splitlines()[0].replace("'", "\""),
                suffix="..." if len(code_text.splitlines()) > 1 else ""
            )
        )
    else:
        # Qute's yank command  won't copy accross multiple lines so we
        # compromise by placing lines on a single line seperated by the
        # specified delimiter
        code_text = re.sub("(\n)+", delimiter, code_text)
        code_text = code_text.replace("'", "\"")
        send_command_to_qute("yank inline '{code}'\n".format(code=code_text))


if __name__ == "__main__":
    main()
