
import datetime
import time

from colorama import Fore
from core.program_generator import playlist as playlist_unprocessed

minute = 60
hour = 3600
day = 86400

playlist = [vid.copy() for vid in playlist_unprocessed]

if not playlist:
    raise ValueError("The playlist is empty.")

session_len = sum(vid["length"] for vid in playlist)

if session_len <= 0:
    raise ValueError("Playlist duration must be positive.")

# Calculate each video's position in the playlist.
p_length = 0

for vid in playlist:
    vid["previous_length"] = p_length
    p_length += vid["length"]
    vid["previous_length_upper"] = p_length

print(f"Session length: {Fore.CYAN}{session_len}{Fore.RESET}.")
print(
    f"The session fits approximately "
    f"{Fore.CYAN}{day // session_len}{Fore.RESET} times throughout the day."
)


def get_playlist_position() -> int:
    """Return seconds elapsed since midnight in the server's local timezone."""
    current_time = datetime.datetime.now().astimezone()

    seconds_since_midnight = (
        current_time.hour * hour
        + current_time.minute * minute
        + current_time.second
    )

    return seconds_since_midnight % session_len


def get_current_video() -> tuple[dict, float]:
    """Return the currently scheduled video and its playback timestamp."""
    position = get_playlist_position()

    for vid in playlist:
        if vid["previous_length"] <= position < vid["previous_length_upper"]:
            return vid, position - vid["previous_length"]

    raise RuntimeError("Could not determine the current playlist video.")


def get_current_playdata() -> tuple[str, float]:
    vid, timestamp = get_current_video()
    return vid["video_uri"], timestamp


def sync_check(query_data) -> tuple[bool, str, float, int, int]:
    """
    Return:
    (is_synced, change_to, timestamp, relative_time, session_time)
    """
    vid, expected_timestamp = get_current_video()

    expected_uri = vid["video_uri"]
    actual_uri = query_data.get("src_now", "")

    try:
        actual_timestamp = float(query_data.get("timestamp", 0))
    except (ValueError, TypeError):
        actual_timestamp = 0

    relative_time = get_playlist_position()

    # Different video: tell the client to load the correct one.
    if actual_uri != expected_uri:
        return (
            False,
            expected_uri,
            expected_timestamp,
            relative_time,
            session_len
        )

    # Same video, but playback position differs.
    if abs(actual_timestamp - expected_timestamp) > 3:
        return (
            False,
            "",
            expected_timestamp,
            relative_time,
            session_len
        )

    return (
        True,
        "",
        expected_timestamp,
        relative_time,
        session_len
    )


print(
    f"Current playlist position: "
    f"{Fore.CYAN}{get_playlist_position()}s{Fore.RESET}"
)

vid, timestamp = get_current_video()

print(
    f"Current video: {Fore.CYAN}{vid['video_uri']}{Fore.RESET}"
)
print(f"Video timestamp: {timestamp}s")
