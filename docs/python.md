# Use from Python
<!-- agent-hint
covers: the FilesMicrophone class, its methods and an example
source: ovos_microphone_plugin_files/__init__.py, test/test_microphone.py
generated: no
verify: python3 docs/check_examples.py
see: docs/audio-files.md, README.md
-->

Use the `FilesMicrophone` class to get chunks of audio from files in your own program.

The example copies `command.wav` into the folder, collects its chunks and prints their number.
Supply your own `command.wav`.

```python
import os
import shutil
import time
from queue import Empty

from ovos_microphone_plugin_files import FilesMicrophone

mic = FilesMicrophone()
os.makedirs(mic.files_folder, exist_ok=True)
mic.start()
shutil.copyfile("command.wav", os.path.join(mic.files_folder, "command.wav"))

chunks = []
deadline = time.monotonic() + 10
while time.monotonic() < deadline:
    try:
        chunk = mic.read_chunk()
    except Empty:
        break
    if chunk is None:
        if chunks:
            break
        time.sleep(0.1)
    else:
        chunks.append(chunk)

mic.stop()
print(len(chunks))
```

## Methods

The class takes the [configuration keys](../README.md#configuration) as keyword arguments.

| Method | Effect |
| :--- | :--- |
| `start()` | Starts to watch the folder. A second call raises `AssertionError`, also after `stop()`. |
| `read_chunk()` | Returns the next chunk as `bytes`, or `None` when no chunk is queued and no file is being read. |
| `stop()` | Removes the queued chunks and stops the watcher. |
| `on_new_file(path)` | Reads one file and queues its chunks. It deletes the file when `autodelete` is `True`. |
| `read_wave_file(wave_file_path)` | A static method. It returns the audio data of one file, with the samples in `frame_data`. |

Call `read_chunk()` only between `start()` and `stop()`. At other times it raises `AssertionError`.

---
[← Prev](audio-files.md) · [Home](index.md)
