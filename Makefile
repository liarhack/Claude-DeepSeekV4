.PHONY: install uninstall manual help check-claude

PYTHON ?= python

help: ## Bu yardimi goster
	@echo "Claude DeepSeek V4 Kurulum Araci"
	@echo ""
	@echo "Hedefler:"
	@echo "  make install       Etkilesimli kurulumu baslat"
	@echo "  make manual        Manuel kurulum talimatlarini goster"
	@echo "  make check-claude  Claude Code yuklu mu kontrol et"
	@echo "  make help          Bu yardimi goster"

install: ## Etkilesimli kurulum
	$(PYTHON) installer/setup.py

manual: ## Manuel talimatlar
	$(PYTHON) installer/setup.py --manual

check-claude: ## Claude Code kontrolü
	@command -v claude >/dev/null 2>&1 && claude --version || echo "Claude Code bulunamadi"