from pathlib import Path
import winsound


def playsound(sound: str, block: bool = True) -> None:
    flags = winsound.SND_FILENAME
    if not block:
        flags |= winsound.SND_ASYNC
    winsound.PlaySound(str(Path(sound)), flags)
