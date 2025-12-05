# Лабораторная работа 14 — IoT + облачный сервис (Python, Mosquitto, Render)

Цель: подключить IoT-устройство (симулятор) к MQTT-брокеру Mosquitto, принимать данные в облачном сервисе (FastAPI) и показывать дашборд. Проект использует публичный Mosquitto-брокер (`test.mosquitto.org`) и бесплатный хостинг Render для размещения FastAPI приложения.

Состав проекта
- main.py — FastAPI приложение (подписывается на MQTT, предоставляет REST API и веб-дашборд)
- mqtt_client.py — MQTT подписчик и in-memory хранилище
- sensor_simulator.py — симулятор устройства (публикует JSON-телеметрию)
- requirements.txt — зависимости
- templates/index.html — веб-дашборд
- Dockerfile — опционально для деплоя

Как запустить локально (быстрый путь)
1. Клонируйте репозиторий
2. Создайте виртуальное окружение и установите зависимости:
   python -m venv venv
   source venv/bin/activate  # или venv\Scripts\activate на Windows
   pip install -r requirements.txt
3. Запустите FastAPI приложение:
   export MQTT_BROKER=test.mosquitto.org
   uvicorn main:app --host 0.0.0.0 --port 8000
4. Откройте в браузере http://localhost:8000 — дашборд будет запрашивать /api/latest
5. В другом терминале запустите симулятор:
   python sensor_simulator.py --device-id dev01 --broker test.mosquitto.org --interval 2

Если вы хотите поднять собственный Mosquitto (локально, Docker)
1. Установите Docker
2. Запустите командой:
   docker run -d --name mosquitto -p 1883:1883 -p 9001:9001 eclipse-mosquitto
3. Измените окружение в запуске:
   export MQTT_BROKER=YOUR_MACHINE_IP_OR_HOSTNAME
   (Учтите: если вы деплоите на Render, Render не увидит ваш локальный mosquitto за NAT)

Деплой на Render (публичный URL)
1. Создайте репозиторий на GitHub и пушьте все файлы.
2. Зарегистрируйтесь на https://render.com и создайте Web Service.
   - Connect GitHub, выберите репозиторий.
   - Runtime: Python.
   - Build Command: pip install -r requirements.txt
   - Start Command: gunicorn -k uvicorn.workers.UvicornWorker main:app -b 0.0.0.0:$PORT
3. В переменных окружения Render установите (если нужно):
   - MQTT_BROKER = test.mosquitto.org
   - MQTT_PORT = 1883
4. Разверните — получите публичный URL (например https://your-service.onrender.com).
Проверка: откройте URL — дашборд и /api/latest должны работать. Симулятор должен публиковать в test.mosquitto.org, а Render приложение считать эти сообщения.

Что включить в отчёт
- Цель работы (указана в начале)
- Теоретическая часть (MQTT — pub/sub, QoS, retained, TLS)
- Выбор платформы: Mosquitto (публичный тестовый broker) + Render (хостинг FastAPI)
- Скриншоты: запуск симулятора (терминал), приходящие сообщения (лог приложения или API), дашборд (веб-страница)
- Полный код (все файлы проекта)
- Выводы: краткий анализ работы, возможные улучшения (авторизация TLS, persist storage — Postgres/Redis, поддержка нескольких устройств)

Безопасность и замечания
- Публичный broker test.mosquitto.org — тестовый, не используйте для чувствительных данных.
- Для производства: используйте TLS и аутентификацию на брокере (или облачный брокер с ACL).
- Render сервис подключается к публичному broker'у. Если хотите собственный брокер в облаке — можно запустить mosquitto в облаке (VM / Docker) с публичным IP.

Доп. улучшения (для "отлично")
- Подключить реальный датчик (ESP32 + DHT22) — код ESP32 приведён в методичке.
- Хранить данные в базе (Postgres/InfluxDB/Timescale).
- Добавить аутентификацию на API.
- Графики по времени (Chart.js + timestamps).

--- Конец README