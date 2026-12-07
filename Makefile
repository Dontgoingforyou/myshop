# Подъём стенда: make up. Остановка: make down.
# Данные базы и RabbitMQ в volume остаются.
# Нужен заполненный .env. Сайт: http://127.0.0.1:8000/

COMPOSE=docker compose

.PHONY: up down

up:
	$(COMPOSE) up --build -d

down:
	$(COMPOSE) down
