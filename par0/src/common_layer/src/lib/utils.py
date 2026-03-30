import cgi
import copy
import io
import math
import random
import re
import string
import traceback
from calendar import timegm
from datetime import date, datetime, timezone
from decimal import Decimal
from os import listdir
from os.path import isfile, join
from typing import List, Optional, IO, Union, Any
from urllib.parse import parse_qs

import simplejson as json
from aws_lambda_powertools import Logger

from .headers_util import get_cors_headers

logger = Logger()
encodings = ["utf-8", "ISO-8859-1", "windows-1250", "windows-1252"]
DECIMAL_PRECESSION = 5


def id_generator(size=6, chars=string.ascii_uppercase + string.digits):
    return "".join(random.choice(chars) for _ in range(size))


def json_serial(obj):
    """JSON serializer for objects not serializable by default json code"""
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    raise TypeError("Type %s not serializable" % type(obj))


def deep_copy(obj):
    # tmp = json.dumps(obj)
    # return json.loads(tmp, use_decimal=True)
    return copy.deepcopy(obj)


def coalesce(*arg):
    """Return first item that is not None."""
    return next((a for a in arg if a is not None), None)


def chunks(lst: list, n: int) -> list:
    """
    Yield successive n-sized chunks from lst.
    @param lst: list to break into chunks
    @param n: number of chunks
    @return: list of chunks
    """
    for i in range(0, len(lst), n):
        yield lst[i: i + n]


def to_camel_case(snake_str):
    components = snake_str.split("_")
    # We capitalize the first letter of each component except the first one
    # with the 'title' method and join them together.
    return components[0] + "".join(x.title() for x in components[1:])


def to_class_case(snake_str):
    components = snake_str.split("_")
    # We capitalize the first letter of each component
    # with the 'title' method and join them together.
    return "".join(x.title() for x in components[0:])


def dict_keys_to_lower(d: dict) -> dict:
    """
    Return a new dictionary with all keys lowercase
    @param d: dictionary to convert
    @return: new dictionary
    """
    return {k.lower(): v for k, v in d.items()}


def gen_api_response_body(data=None,
                          http_code: int = 200,
                          headers: dict = None,
                          data_nesting: bool = False,
                          json_encode_body: bool = True) -> dict:
    if data is None:
        data = {}
    if headers is None:
        headers = {}
    if data_nesting:
        data = {"data": data}
    if json_encode_body:
        body = json.dumps(data, default=str)
    else:
        body = data
    try:
        resp = {
            "statusCode": http_code,
            "isBase64Encoded": False,
            "headers": get_cors_headers() | {"Content-Type": "application/json"} | headers,
            "body": body,
        }
    except Exception:
        logger.error(f"Error: {str(traceback.format_exc())}")
        resp = {
            "statusCode": 500,
            "isBase64Encoded": False,
            "headers": get_cors_headers() | {"Content-Type": "text/text"},
            "body": "Unknown error happened in gen_api_response_body",
        }
    return resp


def get_files(path: str, ext: str = "") -> List[str]:
    """
    Return list of file names in alphabetical order inside provided path non-recursively.
    Omitting files not ending with ext."""
    ret = [
        f
        for f in listdir(path)
        if isfile(join(path, f)) and (not ext or not f.endswith(ext))
    ]
    ret.sort()
    return ret


# tests if value is can be converted to float
def is_float(v) -> bool:
    """
    Check if v can be converted to float
    @param v: value to check
    @return: True if value can be converted to int, False otherwise
    """
    try:
        float(v)
        return True
    except (ValueError, TypeError):
        return False


# tests if value is can be converted to int
def is_int(v) -> bool:
    """
    Check if v can be converted to int
    @param v: value to check
    @return: True if value can be converted to int, False otherwise
    """
    try:
        int(v)
        return True
    except (ValueError, TypeError):
        return False


def is_date(v: str, fmt: str = "%Y/%m/%d") -> bool:
    """
    Check if v is a valid date by using the provided fmt
    @param v: string value to check
    @param fmt: format used to determine if date is valid
    @return: true if date is valid, False otherwise
    """
    try:
        datetime.strptime(v, fmt)
        return True
    except ValueError:
        return False


def open_and_detect_encoding(file_name: str) -> Optional[IO]:
    """
    Attempt to open a file with correct encoding
    @param file_name: Name of file to open read only
    @return: IO object opened read only with correct encoding or None if encoding could not be determined
    """
    for enc in encodings:
        try:
            fh = open(file_name, "r", encoding=enc)
            fh.readlines()
            fh.seek(0)
        except UnicodeDecodeError:
            print("got unicode error with %s , trying different encoding" % enc)
        else:
            print("opening the file with encoding:  %s " % enc)
            return fh
    return None


def read_and_detect_encoding(f):
    """
    Try to detect encoding of data
    @param f: a readable stream
    @return: decoded data or None if encoding could not be determined
    """
    data = f.read()
    for enc in encodings:
        try:
            ret = data.decode(enc)
        except UnicodeDecodeError:
            print("got unicode error with %s , trying different encoding" % enc)
        else:
            print("opening the file with encoding:  %s " % enc)
            return ret

    return None


def has_value(v, search: str, depth: int = 0) -> bool:
    """
    Recursively search data structure for search value
    @param v: the value to search within
    @param search: the value to search for
    @param depth: used internal to control recursion
    @return: True if search is found within v, False otherwise
    """
    # don't go more than 3 levels deep
    if depth > 4:
        return False
    # if is a dict, search all dict values recursively
    if isinstance(v, dict):
        for dv in v.values():
            if has_value(dv, search, depth + 1):
                return True
    # if is a list, search all list values recursively
    if isinstance(v, list):
        for li in v:
            if has_value(li, search, depth + 1):
                return True
    # if is an int, trim off .00 for search if it exists then compare
    if isinstance(v, int):
        search = search.rstrip(".00")
        if str(v) == search:
            return True
    # if is a float, truncate string version of float to same size as search
    if isinstance(v, float):
        v = str(v)[0: len(search)]
        if search == v:
            return True
    # if is a string, strip and lowercase it then check if string starts with search
    if isinstance(v, str):
        if v.lower().strip().startswith(search) or v.lower().strip().endswith(search):
            return True
    return False


def is_zero(val) -> bool:
    """
    Ensure value is numeric and equal to zero within epsilon
    @param val: to check for zeroness
    @return: True if value is zero within epsilon, False otherwise
    """
    if val is None:
        return False
    t = type(val)
    if t is Decimal:
        return round(val, DECIMAL_PRECESSION).is_zero()
    if t is float:
        return math.isclose(round(val, 5), 0, rel_tol=1e-05)
    if t is int:
        return 0 == val
    return False


def non_zero(val) -> bool:
    """
    Returns opposite of is_zero
    @param val:
    @return: True if value is not zeroish, False otherwise
    """
    return not is_zero(val)


def is_valid_email(email: str) -> bool:
    """
    Validate email
    @param email: string to validate
    @return: True if email is valid, False otherwise
    """
    if not email:
        return False
    # Regular expression for email validation
    regex = "^[a-z0-9]+[\\._]?[a-z0-9]+[@]\\w+[.]\\w{2,3}$"
    if re.search(regex, email, re.IGNORECASE):
        return True
    else:
        return False


def is_valid_password(password: str) -> Union[str, bool]:
    """
    Validate password length and complexity
    @param password: string to validate
    @return: True if valid, string with error message otherwise
    """
    if not password:
        return "Must provide password"
    if len(password) < 8:
        return "Password must be at least 8 characters"
    if len(password) > 80:
        return "Password cant exceed 80 characters"
    if len(password) == 80:
        if password[0:5] != "JDJiJ":
            return "Password not hashed correctly"
        return True  # password is already hashed
    if not re.search("[a-z]", password):
        return "Password must contain at least one lowercase character"
    if not re.search("[A-Z]", password):
        return "Password must contain at least one uppercase character"
    if not re.search("[0-9]", password):
        return "Password must contain at least one number"
    if not re.search("""[!@#$%^&* ()_+\\-=,.<>;':"\\[\\]{}`~]""", password):
        return "Password must contain at least one special character"
    return True


def fields_from_form_or_body(fields: list, body: Union[dict, str], headers: dict) -> dict:
    """
    Builds a dictionary with keys for each field in fields list using values from body as json or a form.
    @param fields: list of fields that should be added to dictionary
    @param body: url encoded form string or dictionary
    @param headers: headers dictionary used to determine body encoding
    @return: dictionary with keys for each field
    """
    ret = {}
    if "application/x-www-form-urlencoded" in headers.get("content-type", ""):
        # Parse the request body as form URL encoded
        b = parse_qs(body)
        for f in fields:
            ret[f] = b[f][0] if f in b else None
    elif "multipart/form-data" in headers.get("content-type", ""):
        form = cgi.FieldStorage(
                fp=io.BytesIO(body.encode('utf-8')),
                environ={'REQUEST_METHOD': 'POST', 'CONTENT_TYPE': headers.get("content-type", "")}
        )
        for f in fields:
            v = form.getvalue(f)
            ret[f] = v if v else None

    else:
        # Parse the request body as JSON
        b = json.loads(body)
        for f in fields:
            ret[f] = b[f] if f in b else None

    return ret


def remove_blank_items(items: list) -> list:
    """
    Removes None and empty strings from list of items
    @param items: list
    @return: new list
    """
    return [i for i in items if i is not None and i != ""]


def dict_convert_decimal(d: dict) -> dict:
    """
    Do shallow inspection of dictionary for Decimal types and convert to int or float
    @param d: dictionary to inspect
    @return: new dictionary with values converted
    """
    return {k: float(v) if isinstance(v, Decimal) and v % 1 != 0 else int(v) if isinstance(v, Decimal) else v for k, v
            in d.items()}


def extract_fields(fields: List[str],
                   data: dict,
                   default_value: Any = "",
                   create_missing: bool = True) -> dict:
    """
    Returns a dictionary populated with by data with specified fields. If field does not exist in data it defaults to empty string
    @param fields: list of fields to extract
    @param data: dictionary with values to extract
    @param create_missing: add missing data fields to output
    @return: new dictionary populated with all fields specified
    """
    ret = {}
    for f in fields:
        if f in data:
            ret[f] = data[f]
        elif create_missing:
            ret[f] = default_value
    return ret


def now() -> int:
    """
    Return current time in unix epoch seconds
    @return: unix epoch seconds
    """
    return timegm(datetime.now(tz=timezone.utc).utctimetuple())


def unique_list(items: list) -> list:
    """
    Return list of unique items from a list of items
    @param items:
    @return: unique list of items
    """
    return list(set(items))


def validate_uuidv4(uuid_string: str) -> bool:
    """
    Validate that a string is a valid UUIDv4.
    @param uuid_string: A string that may or may not be a valid UUIDv4.
    @return bool: True if the string is a valid UUIDv4, False otherwise.
    """
    if not uuid_string:
        return False
    uuid_regex = re.compile(r'^(?i)[\dA-F]{8}-[\dA-F]{4}-[\dA-F]{4}-[\dA-F]{4}-[\dA-F]{12}$')
    return bool(uuid_regex.match(uuid_string))


def build_ls_api_base(event: dict) -> str:
    return f"""http://{event["headers"]["Host"]}/restapis/{event["requestContext"]["apiId"]}/ags-{event["requestContext"]["apiId"]}-api/_user_request_"""
