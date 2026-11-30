from PyQt6.QtCore import QTime

def seconds_until_alarm(alarm):
    now = QTime.currentTime()
    alarm_time = QTime.fromString(alarm['time'], 'HH:mm')

    seconds = now.secsTo(alarm_time)
    return seconds % (24 * 60 * 60)

def find_next_alarm(alarms):
    return min(alarms, key=seconds_until_alarm, default=None)