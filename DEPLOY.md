# Публикация BESSPREDEL

## 1. GitHub

Репозиторий проекта — [Matvey-web1/Python-Project](https://github.com/Matvey-web1/Python-Project). Публикация исходников и размещение работающего приложения выполняются отдельно.

Для первой загрузки из распакованного архива нужны Git, Python 3.10+ и учётная запись с правом записи в репозиторий и добавления файлов workflow. Если используете GitHub CLI, выполните `gh auth login --web --git-protocol https --scopes workflow` и `gh auth setup-git`. При первом использовании Git задайте свои user.name и user.email в настройках Git.

На macOS откройте терминал в папке проекта и выполните

```bash
python3 scripts/publish.py
```

На Windows используйте `py scripts/publish.py`. Команда склонирует main во временную папку, создаст ветку besspredel и отправит файлы из списка scripts/release.txt. В список включены изображения, миграция и скрытая папка .github. Файлы .env, пароли, локальная база и node_modules туда не входят. Скрипт предназначен для первого размещения. Он не выполняет force push и не изменяет main.

После успешной загрузки проверьте [Actions](https://github.com/Matvey-web1/Python-Project/actions). Дождитесь зелёных отметок для integration и compose. Для переноса в основную ветку откройте [сравнение веток](https://github.com/Matvey-web1/Python-Project/compare/main...besspredel), проверьте изменения и создайте Pull Request. До слияния указывайте преподавателю прямую ссылку на ветку с проектом.

## 2. Размещение на VPS

Для полного запуска нужен сервер с Docker Compose v2, Git, Python 3 и доменом. Направьте DNS-запись домена на сервер. Порты 80 и 443 должны быть свободны и доступны для входящих соединений. База и Redis остаются во внутренней сети Docker.

Для первой установки из опубликованной ветки на чистом VPS выполните

```bash
git clone --branch besspredel https://github.com/Matvey-web1/Python-Project.git
cd Python-Project
python3 scripts/configure.py
docker compose -f docker-compose.yml -f compose.vps.yml config --quiet
docker compose -f docker-compose.yml -f compose.vps.yml up -d --build --wait
docker compose -f docker-compose.yml -f compose.vps.yml ps
```

Можно также перенести распакованный архив на VPS и начать с команды настройки из папки проекта. Скрипт спросит адрес и пароль нового администратора, а также домен без https://. JWT_SECRET и пароль PostgreSQL создаются случайно и записываются в .env с ограниченными правами. Эти параметры нужно задать до создания тома базы данных. После первого запуска можно убрать ADMIN_EMAIL и ADMIN_PASSWORD из .env и пересоздать API. Учётная запись сохранится в PostgreSQL. Не публикуйте .env.

В конфигурации для VPS Caddy принимает HTTPS и передаёт запросы в API. Его внутренний IP задан как доверенный прокси для определения клиентского IP при ограничении входов. Если подсеть 172.28.91.0/24 уже занята, согласованно поменяйте подсеть, IP прокси и FORWARDED_ALLOW_IPS в compose.vps.yml.

## 3. Проверка перед сдачей

Откройте HTTPS-адрес своего домена с другого устройства. Проверьте /health, /docs и /redoc, зарегистрируйте учебный аккаунт и оформите заказ. Убедитесь, что появилось подтверждение. Если его нет, проверьте `docker compose logs --tail 80 worker`. Для сдачи укажите ссылку на исходники, публичный HTTPS-адрес магазина и ссылку на успешный запуск Actions. GitHub Pages не запускает FastAPI, PostgreSQL и Celery.
