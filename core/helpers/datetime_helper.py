from datetime import datetime, timedelta
import logging

log = logging.getLogger()
gunicorn_logger = logging.getLogger("gunicorn.error")
log.handlers = gunicorn_logger.handlers
log.setLevel(gunicorn_logger.level)

date_format = "%Y-%m-%d"
date_time_format_second = "%Y-%m-%d %H:%M:%S"
datetime_format_with_microseconds = "%Y-%m-%d %H:%M:%S.%f"


class DateTimeHelper:
    def merge_date_time(start, time_str):
        time_str = str(start.date()) + " " + str(time_str)
        time_object = datetime.strptime(time_str, datetime_format_with_microseconds)
        return time_object

    def add_millisecond_time(time):
        add_millisecond = time + timedelta(milliseconds=2)
        return add_millisecond

    def build_datetime_obj(date_time):
        return datetime.strptime(date_time, date_time_format_second)

    def build_date_obj(date):
        return datetime.strptime(date, date_format)

    def string_to_time(time_str):
        reverse_str = time_str[::-1]
        if reverse_str[3] == ".":
            time_obj = datetime.strptime(time_str, "%H:%M:%S.%f").time()
        else:
            time_obj = datetime.strptime(time_str, "%H:%M:%S").time()
        return time_obj
