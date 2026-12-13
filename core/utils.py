
def convert_to_seconds(hours:int,minutes:int,seconds:int):
    return int(seconds) + int(minutes) * 60 + int(hours) * 60 * 60