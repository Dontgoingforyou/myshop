# Подъём стенда: make up. Остановка: make down.
# Данные базы и RabbitMQ в volume остаются.
# Нужен заполненный .env. Сайт: http://127.0.0.1:8000/
# Туннель для уведомлений ЮKassa: make tunnel
# Адрес https://….lhr.life меняется при каждом запуске.

COMPOSE=docker compose

.PHONY: up down tunnel

up:
	$(COMPOSE) up --build -d

down:
	$(COMPOSE) down

tunnel:
	ssh -o StrictHostKeyChecking=accept-new -o ServerAliveInterval=30 -o ExitOnForwardFailure=yes -R 80:127.0.0.1:8000 nokey@localhost.run
