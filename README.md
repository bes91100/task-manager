# Task Manager — ЛР №3 Kubernetes

Windows, Docker Desktop (Linux containers), Python, Minikube, kubectl. Старые исходники ЛР2 находятся в legacy-lab2; SQLite-файлы не включены. Новые данные создаются в PostgreSQL. Пароль в учебном Secret — демонстрационный, не для production.

## Запуск вручную (PowerShell из корня)

```powershell
minikube start --driver=docker --cpus=2 --memory=4096 --nodes=1
kubectl --context minikube get nodes
powershell -ExecutionPolicy Bypass -File scripts/setup.ps1
powershell -ExecutionPolicy Bypass -File scripts/build.ps1 -Tag v1
powershell -ExecutionPolicy Bypass -File scripts/deploy.ps1 -Tag v1
powershell -ExecutionPolicy Bypass -File scripts/smoke.ps1
kubectl --context minikube port-forward -n task-manager svc/gateway 8081:80
```

Открыть http://localhost:8081 — просмотр данных и ссылки Swagger для всех сервисов. Для повторной ручной сборки используйте новый тег (v2 и т.д.). Не закрывайте терминал port-forward, пока используете приложение.

## Jenkins

Скопируйте содержимое архива в существующий репозиторий (не удаляйте .git). Сохраните прежнюю ветку/копию проекта. Старые корневые app, Dockerfile, Compose и GitHub workflows при необходимости уберите после резервного копирования; новый Pipeline их не использует. Не переносите старые .db и виртуальные окружения в Git. Jenkins должен работать под Windows-пользователем с доступом к Docker, Minikube и kubeconfig. Проверьте под этим же пользователем `docker info`, `minikube status`, `kubectl --context minikube get nodes`, `python --version`. При необходимости настройте PATH службы Jenkins и перезапустите её. Кластер должен быть запущен заранее.

Ветка main автоматически собирает 6 образов с тегом BUILD_NUMBER, загружает их непосредственно в Minikube, применяет манифесты и запускает smoke-тесты. Docker Hub не требуется, PAT не используется. Jenkins не останавливает кластер после сборки. Если номер сборки сброшен, используйте уникальные теги. В иных ветках выполняются Checkout и Setup. В Jenkins оставьте Multibranch Pipeline и существующий webhook; обновите main и проверьте Build Now. Smoke-тест использует отдельный порт 18081, порт 8081 для демонстрации можно оставить открытым.

## Демонстрация

```powershell
kubectl --context minikube get pods -n kube-system
kubectl --context minikube get deploy,rs,pods,svc,pvc -n task-manager -o wide
1..30 | ForEach-Object { (Invoke-WebRequest -UseBasicParsing http://localhost:8081/api/tasks).Headers['X-Served-By'] } | Group-Object
```

Ожидается 18 подов: 5 сервисов × 3, 2 gateway, 1 PostgreSQL. Распределение запросов не обязано быть равномерным.

Во втором терминале запустите:

```powershell
while ($true) { try { (Invoke-WebRequest -UseBasicParsing http://localhost:8081/api/tasks -TimeoutSec 3).StatusCode } catch { 'ERR' }; Start-Sleep -Milliseconds 300 }
```

В третьем терминале:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/demo-selfheal.ps1
```

Зафиксируйте фактические ответы и новый под. Ctrl+C останавливает наблюдение. Для дополнительной проверки: `kubectl --context minikube rollout restart deployment/tasks-service -n task-manager`.

Ограничения: одна нода и один PostgreSQL не обеспечивают доступность при отказе компьютера/БД; проверка межсервисных ссылок не является распределённой транзакцией, возможны гонки; учебный пароль, нет авторизации API. Для удаления связанных объектов используется запрет удаления (409). Данные сохраняются при замене подов, но удаление namespace/кластера может удалить данные. Старые SQLite данные не мигрируются.

## Проверки при подготовке архива

Проверен синтаксис Python и YAML. Пять отдельных Uvicorn-процессов с временными SQLite-базами прошли четыре сценария smoke_test.py через тестовый маршрутизатор (health, сквозной CRUD, неверные ссылки, теги). Это не проверка PostgreSQL, Nginx, Docker, Jenkins или Kubernetes: их необходимо проверить на Windows по инструкции.
