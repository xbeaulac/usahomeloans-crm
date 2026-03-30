from decimal import Decimal
from re import sub

import dateutil.parser as dtparser

from ...get_logger import logger
from ...utils import DECIMAL_PRECESSION

logger = logger()


class MapperUtils:
    @classmethod
    def parse_field_label(cls, field):
        if "Type" not in field and "LabelDetection" not in field:
            return None
        if (
            "LabelDetection" not in field
            or field["LabelDetection"] is None
            and field["Type"] is not None
        ):
            return field["Type"]["Text"]
        return field["LabelDetection"]["Text"].replace(":", "").replace("\n", " ")

    @classmethod
    def parse_field_value(cls, field):
        if "ValueDetection" not in field or "Text" not in field["ValueDetection"]:
            return None
        return field["ValueDetection"]["Text"]

    @classmethod
    def parse_summary_fields(cls, summary_fields) -> ({}, []):
        summary_fields_map = {}
        summary_fields_values = []
        for field in summary_fields:
            label = cls.parse_field_label(field)
            value = cls.parse_field_value(field)
            summary_fields_values.append(value)
            if label is not None:
                if label not in summary_fields:
                    summary_fields_map[label] = value
                else:
                    existing_value = summary_fields_map[label]
                    if type(existing_value) is list:
                        existing_value.append(value)
                    else:
                        summary_fields_map[label] = [existing_value, value]
        return summary_fields_map, summary_fields_values

    @classmethod
    def parse_line_item_fields(cls, line_item_fields) -> ({}, []):
        return cls.parse_summary_fields(
            line_item_fields
        )  # TODO: replace with custom if needed

    @classmethod
    def currency_to_number(cls, value):
        resp = 0
        try:
            resp = Decimal(sub(r"[^\d.]", "", value))
        except Exception:
            pass
        return round(resp, DECIMAL_PRECESSION)

    @classmethod
    def qty_to_number(cls, value):
        resp = 0
        try:
            resp = Decimal(sub(r"[^\d.]", "", value))
        except Exception:
            logger.info(f"DEBUG: {value} cannot be parsed into a valid Decimal")
        return round(resp, 0)

    @classmethod
    def find_by_substr(cls, substr, collection_to_search):
        if type(collection_to_search) is dict or type(collection_to_search) is object:
            some_key = next(
                (s for s in collection_to_search.keys() if substr in s), None
            )
            if some_key is not None:
                return collection_to_search[some_key]
        else:
            return next((s for s in collection_to_search if substr in s), None)

    @classmethod
    def find_with_all_strings(cls, substrings, collection_to_search):
        for key_or_value in collection_to_search:
            count = 0
            for substr in substrings:
                if substr in key_or_value:
                    count = count + 1
            # logger.info(f"some_key: {some_key} and count={count}")
            if count == len(substrings):
                if (
                    type(collection_to_search) is dict
                    or type(collection_to_search) is object
                ):
                    return collection_to_search[key_or_value]
                else:
                    return key_or_value
        return None

    @classmethod
    def parse_date(cls, source: str) -> str:
        try:
            date = dtparser.parse(source, fuzzy=True)
            return date.isoformat()
        except ValueError:
            return None
