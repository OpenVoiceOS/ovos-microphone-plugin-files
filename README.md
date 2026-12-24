# OVOS Files Microphone
<!-- agent-hint
covers: what the plugin does, how to install it, its configuration keys and first use
source: ovos_microphone_plugin_files/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) microphone plugin reads audio from files in a folder, not from a sound card.
Use it to send recorded speech to the listener, for example in a test or a demo.
The plugin reads files on [Linux only](docs/audio-files.md#linux-only).

## Install

```bash
uv pip install --prerelease=allow ovos-microphone-plugin-files
```

The stable release does not declare `SpeechRecognition`, which the plugin imports. For this reason, install the prerelease.

Install it in the environment that runs the listener, [ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener).
The plugin requires `ovos-plugin-manager` below 3.0.0.

## Configuration

Set the plugin in `mycroft.conf`:

```json
{
  "listener": {
    "microphone": {
      "module": "ovos-microphone-plugin-files",
      "ovos-microphone-plugin-files": {
        "autodelete": true
      }
    }
  }
}
```

The inner block is optional. It takes these keys:

| Key | Default | Effect |
| :--- | :--- | :--- |
| `files_folder` | `~/file_microphone` | The folder that the plugin watches. Give a full path, because the plugin does not expand `~` in your value. |
| `autodelete` | `true` | The plugin deletes a file after it reads the file. |
| `timeout` | `5.0` | Seconds that the plugin waits for the next chunk while it reads a file. |
| `sample_rate` | `16000` | The sample rate, in Hz, that the plugin reports to the listener. |
| `sample_width` | `2` | The bytes in each sample that the plugin reports. |
| `sample_channels` | `1` | The number of channels that the plugin reports. |
| `chunk_size` | `4096` | The bytes in each chunk of audio. |

The `sample_*` keys do not convert the audio.

The block also accepts `fallback_module`, the name of another microphone plugin.
`ovos-plugin-manager` loads that plugin when this plugin fails to load.
This needs a block for that plugin in `listener.microphone`. The block can be empty.
An unknown key makes the plugin fail to load.

## First use

1. Make the folder. The plugin does not make it, and it must exist before the listener starts.

   ```bash
   mkdir -p ~/file_microphone
   ```

2. Set the configuration above, then restart the listener.
3. Copy a WAV file into the folder. Use a 16000 Hz, 16-bit, mono file.

   ```bash
   cp command.wav ~/file_microphone/
   ```

With the default settings, the plugin reads the copy and then deletes it.
In wake word mode, the file must contain the wake word, the command and then silence.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Audio files](docs/audio-files.md) | Which files the plugin reads, the format, and the limits |
| [Use from Python](docs/python.md) | The class, its methods and an example |
| [Microphone plugins](https://openvoiceos.github.io/beta-technical-manual/mic-plugins/) (OVOS technical manual) | The other microphone plugins of OVOS |

## License

[Apache-2.0](LICENSE)
