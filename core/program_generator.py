
from core.utils import convert_to_seconds
from json import load as json_load
import os
from itertools import cycle

playlist = []

cast_data = json_load(open(os.path.join(
    "data",
    "cast_data.json"
)))

time_count = 0

for cast_time,data in cast_data.items():
    time_unsplit = cast_time.split(":")
    hour = time_unsplit[0]
    minute = time_unsplit[1]
    cast_time_seconds = convert_to_seconds(
        hour,minute,0
    )

    ends_time_unsplit = data['ends'].split(":")
    hour = ends_time_unsplit[0]
    minute = ends_time_unsplit[1]

    end_time_seconds = convert_to_seconds(
        hour,minute,0
    )

    accumulated_time = 0
    vidc = 0

    section_duration = end_time_seconds - cast_time_seconds

    if section_duration <= 0:
        section_duration += 86400

    for video in cycle(data['videos']):
        accumulated_time += video['length']
        playlist.append(video)
        vidc += 1
        if accumulated_time >= section_duration:
            break

    print(f"Section {data['name']} occupies {vidc} videos")