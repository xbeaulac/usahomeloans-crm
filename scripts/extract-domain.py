#!/usr/bin/env python

import re
import sys


# print( "extract domain")
def extract_domain(value):
    pattern = r"^.*dev-domain=([a-zA-z0-9][a-zA-z0-9\-]*[a-zA-z0-9]).*$"
    result = re.findall(pattern, value)
    return result


result = extract_domain(sys.argv[1])
if len(result) > 0:
    print(result[0])

sys.exit(0)
