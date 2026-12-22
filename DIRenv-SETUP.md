# Nix flake + direnv + uv + Make

This project uses a Nix flake to provide `uv`, GNU Make, and Python. With
`direnv` and `nix-direnv` configured, the tools are loaded automatically when
you enter the project directory. The flake shell also runs `uv sync` and
activates the project-local `.venv`.

## Prerequisites (one-time machine setup)

- Install Nix with flakes enabled.
- Install `direnv` and configure its shell hook.
- Install/configure `nix-direnv` so `.envrc` supports `use flake`.

## Start using the project

```sh
direnv allow
```

On directory entry, direnv loads the flake-provided tools (`uv`, `make`, and
Python), synchronizes dependencies with `uv sync`, and activates `.venv`.

The Makefile targets remain available:

```sh
make          # generate README
make update   # generate README
make clean    # remove generated README
make fclean   # remove generated README and .venv
```

You can also run the generator directly:

```sh
uv run python generate.py
```

Optional GitHub token configuration:

```sh
cp .env.example .env
# Edit .env and set GITHUB_TOKEN=...
```

To enter the development shell without direnv, run `nix develop` from the
project directory.
