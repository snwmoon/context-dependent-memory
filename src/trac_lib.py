"""Time conversions and cue timing from the experience sampling application."""

from datetime import datetime, timedelta
import time

import pytz


def averageTime(dateTime, leaving_dateTime):
    time_format = '%Y:%m:%d:%H:%M:%S'
    start_time = dateTime.strftime("%Y:%m:%d:%H:%M:%S")
    end_time = leaving_dateTime.strftime("%Y:%m:%d:%H:%M:%S")

    start = datetime.strptime(start_time, time_format)
    end = datetime.strptime(end_time, time_format)

    half_seconds = (end - start).total_seconds() / 2
    half = start + timedelta(seconds=half_seconds)

    return int(time.mktime(half.timetuple()))

def unix2datetime(unixTime):
    time_format = '%Y:%m:%d:%H:%M:%S'
    temp_dateTime = datetime.fromtimestamp(unixTime).strftime("%Y:%m:%d:%H:%M:%S")

    dateTime = datetime.strptime(temp_dateTime, time_format)
    return dateTime

def datetime2unix(dateTime):
    return int(time.mktime(dateTime.timetuple()))

def getWeekBefore(cuedate):
    nowdate = datetime.date(datetime.today())
    cuedate = datetime.date(cuedate)
    now_week_mon = nowdate - timedelta(days=nowdate.weekday())
    date_diff = (now_week_mon - cuedate).days

    week_before = None
    for i in range(1,11):
        if (date_diff > 7*(i-1)) and (date_diff <= 7*i):
            week_before = i
        else:
            continue
    return week_before

'''
def ISODate2unix(isoTime):
    dateTime = str(isoTime)
    dateTime = dateTime[:19]
    dateTime = datetime.fromisoformat(dateTime)
    local_timezone = pytz.timezone('Asia/Seoul')
    local_date = dateTime.replace(tzinfo=pytz.utc).astimezone(local_timezone)
    return datetime2unix(local_date)
'''
