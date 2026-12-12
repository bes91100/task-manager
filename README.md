# Task Manager — лабораторная № 2

FastAPI, SQLAlchemy, SQLite, Docker Compose, Nginx и Jenkins Multibranch Pipeline.

## Установка в существующий репозиторий

1. Сохраните изменения в lab3-kubernetes, выполните `git switch main` и `git pull origin main`. Не удаляйте .git. Распакуйте содержимое папки task-manager поверх проекта. Старые незаменённые файлы могут остаться; не запускайте старый scripts/deploy.ps1 (он не используется новым Pipeline).
2. В Jenkins → Manage Jenkins → Credentials → System → Global credentials создайте Username with password, ID `dockerhub-creds`, username `bes91100`, password — действующий Docker Hub PAT с Read & Write. Отзовите ранее раскрытый PAT. Проверьте новый PAT через `docker login -u bes91100` (вставить в Password, не в команду). Не сохраняйте токен в Git.
3. Запустите Docker Desktop (Linux containers). Jenkins должен иметь доступ к Docker и Python в PATH. Путь Docker в Jenkinsfile соответствует ранее проверенному пути на компьютере пользователя.
4. Если старые контейнеры с именами fastapi-app/nginx-proxy мешают запуску, сначала сохраните нужные данные и остановите/удалите именно старые контейнеры. Не удаляйте тома. Если порт 8000 занят старым uvicorn, остановите его. Новый том SQLite первоначально пуст, старая локальная БД не импортируется.
5. В терминале: `git add Jenkinsfile docker-compose.yml .dockerignore .gitignore README.md scripts/setup.bat scripts/test.bat scripts/build.bat scripts/push.py scripts/deploy.bat` затем `git commit -m "Refactor Docker Hub CI/CD"` и `git push origin main`.
6. Откройте Jenkins, ветку main. После webhook либо Build Now проверьте все этапы. Для других веток выполняются Checkout, Setup и Test, без публикации и развёртывания.
7. Docker Hub: https://hub.docker.com/r/bes91100/task-manager/tags — номер сборки и latest. Swagger: http://localhost:8000/docs. `docker ps` покажет два контейнера. Приложение остаётся запущенным.

## Как работает авторизация

Python передаёт PAT в stdin Docker CLI напрямую, без echo и PowerShell pipeline. Временная конфигурация Docker и текущий локальный endpoint используются для входа и push; logout очищает временную авторизацию. Неверный PAT это не исправит. Ошибка login/push останавливает Pipeline. Kubernetes не используется.

## Проверки

Исходные API и тесты сохранены. Для локального тестирования: `python -m pytest tests/ -v` (после установки requirements.txt). Для локального запуска без Jenkins: `docker compose up -d --build`. Проверка: `curl.exe -i http://localhost:8000/openapi.json`.
