# Terminal AI

A terminal-native Linux assistant powered by the Google Gemini API.

```sh
ai "how install docker"
ai "check why docker is not starting"
ai --context
ai --explain "find /var/log -type f -mtime +7"
ai -e "show docker service status"
ai --auto "inspect disk and memory usage"
ai update
```

## Features

- Terminal-friendly, structured output (title, summary, prerequisites, ordered steps).
- Commands appear in prominent syntax-highlighted blocks with explicit risk labels.
- `ai update` updates the global pipx installation from the official GitHub `main` branch.
- Detects Linux distribution, version, kernel, architecture, package manager, shell, user, and working directory.
- Uses Google's official `google-genai` Python SDK.
- Configurable Gemini model.
- Structured JSON generation validated by the CLI.
- Optional command execution.
- `--auto` runs only a local allowlist of read-only commands.
- `-e` asks before executing commands not recognized as safe read-only.
- Stops a command sequence after a non-zero exit status.
- API key is read from a private per-user config file or environment variable.

## Requirements

- Python 3.11+
- Linux (local system detection is Linux-oriented).
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).

## Install on Alpine Linux (system-wide)

The recommended Alpine installation uses `pipx` in global mode. This installs the Python application in an isolated environment and exposes the `ai` command system-wide, without installing Python dependencies into Alpine's system Python.

Run the package installation as root (or prefix the commands with `doas` if that is how you administer Alpine):

```sh
apk update
apk add pipx git
pipx install --global .
```

Run the commands from the extracted project directory, where `pyproject.toml` is located. If your Alpine release does not provide `pipx`, check that its matching `community` repository is enabled in `/etc/apk/repositories`; do not mix repositories from different Alpine releases.

Verify the installation:

```sh
command -v ai
ai --version
```

The global executable is normally installed in `/usr/local/bin/ai`.

### Configure your Gemini API key

Run setup as the normal user who will use `ai` (do not use `sudo`/`doas` for this step):

```sh
ai setup
```

This creates configuration files in that user's home directory:

```text
~/.config/ai/
├── config.toml
└── config.env
```

Edit the credentials file:

```sh
nano ~/.config/ai/config.env
```

Set your key:

```sh
GEMINI_API_KEY=your_real_api_key
```

Protect the key file:

```sh
chmod 600 ~/.config/ai/config.env
```

Test the installation:

```sh
ai config
ai --context
ai "how install docker"
```

**System-wide executable, per-user configuration:** all users can invoke `/usr/local/bin/ai`, but each user has their own `~/.config/ai/` settings and API key. Run `ai setup` separately for each user. If you run `ai setup` as root, the files will be created under `/root/.config/ai/`.

### Reinstall from a local checkout or uninstall

From the project directory, update the global installation with:

```sh
pipx install --global --force .
```

Remove it with:

```sh
pipx uninstall --global terminal-ai
```


### Update

After changes are pushed to the official repository, update the global installation from any directory:

```sh
ai update
ai --version
```

The updater uses pipx to reinstall from the official `IFindMe/terminal-ai` GitHub `main` branch. It does not modify `~/.config/ai/`, so your model settings and API key remain in place. Updating requires network access, Git, pipx, and permission to update the global pipx environment (normally root).


## Alternative: isolated installation for one user

If you do not want a system-wide command, install the project with `pipx` in the current user's environment:

```sh
apk add pipx
pipx install .
pipx ensurepath
```

Open a new shell (or follow the PATH instruction printed by `pipx ensurepath`), then verify:

```sh
command -v ai
ai --version
```

## Configuration

`ai setup` creates:

- `~/.config/ai/config.toml`
- `~/.config/ai/config.env`

Default `config.toml`:

```toml
[provider]
name = "gemini"
model = "gemini-3.1-flash-lite"
temperature = 0.2
max_output_tokens = 4096
timeout_seconds = 90

[terminal]
stream = false
color = true

[execution]
auto_execute_readonly = true
require_approval_for_mutations = true
```

Change `model` to another model enabled for your Gemini API project. Free-tier model availability and quotas can change; check Google's current pricing and model pages.

## Usage

### Generate a plan only (default)

```sh
ai "how install docker"
```

No commands are executed by default.

### Execute with confirmation

```sh
ai -e "install docker engine"
```

The application executes commands it recognizes as read-only without an extra prompt. Other commands require explicit confirmation. Declining a command skips it.

### Automatically run read-only inspection commands

```sh
ai --auto "inspect docker, disk space, memory and network"
```

`--auto` skips commands that are not in the local read-only allowlist. It does not automatically approve package installation, service changes, file modifications, or other mutations.

### Other commands

```sh
ai --context
ai config
ai setup
ai update
ai --json "how install docker"
ai --explain "sudo systemctl status docker"
ai --version
ai --help
```

## Execution safety model

The model does not execute commands. It returns a structured plan; the local CLI decides whether a command can be run.

- Default mode: plan only.
- `--auto`: run only locally allowlisted read-only commands.
- `-e`: execute the plan, but ask before commands outside the read-only allowlist.
- Commands are parsed with `shlex` and passed to `subprocess.run()` as an argument vector. The program does not use `shell=True`.
- Shell chaining, pipes, redirections, and multiline commands are rejected.
- The process stops after the first failed command.

This is a conservative starter policy, not a complete sandbox. Review every command before approving it. A command can still be dangerous even if it looks familiar; keep backups and do not approve commands you do not understand. The allowlist is intentionally narrow and should be expanded only with careful tests.

## Data and privacy

- The Gemini API receives the user's prompt and detected system context.
- Do not include passwords, API keys, private keys, or sensitive logs in prompts.
- Google's Gemini API free tier may use submitted content to improve Google products; review the current [Gemini API terms](https://ai.google.dev/gemini-api/terms) before sending sensitive information.
- The API key remains on the local machine and is not included in the prompt.

## Development

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
pytest
```

## Project layout

```text
terminal-ai/
├── ai_cli/
│   ├── config.py       # TOML and API-key configuration
│   ├── context.py      # Local Linux context detection
│   ├── executor.py     # Command policy and subprocess execution
│   ├── gemini.py       # Gemini API integration
│   ├── main.py         # Typer CLI entry point
│   ├── prompts.py      # Terminal-native system prompt
│   ├── render.py       # Rich terminal renderer
│   └── schema.py       # Structured response schema
├── tests/
├── pyproject.toml
├── requirements.txt
└── README.md
```

## License

MIT
