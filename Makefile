UV ?= uv

all: update

# Generate the README using the uv-managed project environment.
update:
	$(UV) run python generate.py

clean:
	rm -f README.md

fclean: clean
	rm -rf .venv

.PHONY: all clean fclean update
