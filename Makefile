VENV = venv
V_BIN = $(VENV)/bin


all: update


$(V_BIN)/python3:
	python3 -m venv $(VENV)
	$(V_BIN)/pip install -r requirements.txt


update: $(V_BIN)/python3
	$(V_BIN)/python3 generate.py


clean:
	rm -f README.md


fclean: clean
	rm -rf venv


.PHONY: clean fclean update
