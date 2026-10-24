.PHONY: help install clean simulate analyze visualize all

PYTHON := python3
SRC := src
DATA := data
FIG := figures

help:
	@echo "Comandos disponibles:"
	@echo "  make install    - instala dependencias"
	@echo "  make simulate   - corre la simulación Monte Carlo"
	@echo "  make analyze    - análisis estadístico"
	@echo "  make visualize  - genera gráficos"
	@echo "  make all        - simulate + analyze + visualize"
	@echo "  make clean      - borra resultados generados"

install:
	$(PYTHON) -m pip install -r requirements.txt

simulate:
	$(PYTHON) -m $(SRC).optimize

analyze:
	$(PYTHON) -m $(SRC).analyze

visualize:
	$(PYTHON) -m $(SRC).visualize

all: simulate analyze visualize

clean:
	rm -rf $(FIG)/*.png $(DATA)/resultados_simulacion.csv
	find . -type d -name __pycache__ -exec rm -rf {} +