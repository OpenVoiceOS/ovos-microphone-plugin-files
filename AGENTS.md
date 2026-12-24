# AGENTS.md

`ovos-microphone-plugin-files` is an OVOS microphone plugin. It reads audio from the files of a folder.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_microphone_plugin_files/__init__.py` | The `FilesMicrophone` class, the whole plugin |
| `ovos_microphone_plugin_files/version.py` | The version, which the release workflows write |
| `pyproject.toml` | Dependencies and the `opm.microphone` entry point |
| `test/test_microphone.py` | Unit tests |
| `docs/` | User documentation. `docs/check_examples.py` compares it with the code |
| `.github/workflows/` | CI and release workflows from `OpenVoiceOS/gh-automations`, and `conventional-label.yml`, which labels pull requests |

## Setup and test

```bash
uv venv .venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest test -v                       # build-tests.yml
uvx ruff@0.15.22 check . --exclude _gh_automations   # lint.yml
.venv/bin/python docs/check_examples.py         # documentation against the code; needs ovos-plugin-manager for `chunk_size`
```

`build-tests.yml` builds the wheel and runs `pytest test` against the installed wheel.
The ruff version and arguments are the defaults of the shared lint workflow.

## Rules

- `opm-check.yml` loads the plugin and validates its `Microphone` interface.
- `license_check.yml` and `pip_audit.yml` check the licences and the known vulnerabilities of the dependencies.
- `release_workflow.yml` publishes a prerelease when a pull request into `dev` is merged, except when the pull request changes only documentation. Do not edit `version.py`.
- `publish_stable.yml` publishes a stable release on a push to `master` or `main`.
- `ovos-plugin-manager` replaces parts of `speech_recognition`. `read_wave_file` supports a source with `read()` and an `AudioSource`, and a test covers both.
