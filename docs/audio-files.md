# Audio files
<!-- agent-hint
covers: how the plugin watches the folder, which files it reads, and what the listener gets
source: ovos_microphone_plugin_files/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/python.md, README.md
-->

This page tells you how to give the plugin a file, and what the listener gets from that file.

```bash
cp command.wav ~/file_microphone/
```

```mermaid
flowchart LR
    A[File in the folder] --> B[Plugin reads the file] --> C[Queue of chunks] --> D[Listener]
```

## Put a file in the folder

- Make the folder before the listener starts.
- Copy or write the file into the folder. The plugin reads it when the writer closes it.
- Do not move a file into the folder. A move inside one file system only renames the file, and the plugin does not read a renamed file.

The plugin also has these limits:

- The plugin does not read a file that is in the folder before the start.
- The plugin does not watch subfolders.
- The plugin tries to read every file as audio. Put only audio files in the folder.

## Audio format

Use a WAV file with 16000 Hz, 16-bit, mono PCM audio. The reader also opens AIFF and FLAC files.
A FLAC file can need the `flac` program.

The plugin mixes a stereo file to mono. It does not change the sample rate or the sample width.
A file with a different rate or width gives wrong audio to the listener.

## Chunks

The plugin cuts the audio into chunks of 4096 bytes. In the default format, one chunk is 0.128 seconds.
The plugin drops the last part of a file when that part is shorter than one chunk.

The plugin does not play a file in real time. The listener gets each chunk as soon as it asks for the chunk.

## What the listener does

The listener processes the chunks as it processes microphone audio.
In wake word mode, the file must contain the wake word before the command.

After the last chunk, `read_chunk` returns `None`. `ovos-dinkum-listener` then reads again and gets no silence from the plugin.
For this reason, the file must end with the silence that ends the command.

While no chunk is queued and no file is being read, `read_chunk` returns `None` at once. The loop of the listener then runs without a pause.

## After the read

- With `autodelete` set to `true`, the plugin deletes the file.
- With `autodelete` set to `false`, the file stays. The plugin reads it again only when a program writes it again.
- When the read fails, the plugin logs `failed to process file` and keeps the file.

## A file that gives no audio

While the plugin reads a file, `read_chunk` waits up to `timeout` seconds for a chunk.
A file that is not audio, or that is shorter than one chunk, gives no chunk.
Then the wait can end with the error `queue.Empty`. `ovos-dinkum-listener` stops when a read raises an error.

## Linux only

The plugin reads a file after the file watcher of `ovos-utils` reports that the file is closed.
The `watchdog` library sends this report only through inotify, a Linux interface.
On other systems, the plugin reads no file from the folder.

---
[Home](index.md) · [Next →](python.md)
