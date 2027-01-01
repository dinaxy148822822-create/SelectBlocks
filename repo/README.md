# Sileo / Zebra APT source · APT-источник

Канонический адрес источника — **GitHub Pages**: он не использует `raw.githubusercontent.com` и работает как для страницы с кнопками, так и для APT-клиентов.

## Русский

| Вариант | Адрес источника |
| --- | --- |
| Rootless (iOS 15+, arm64/arm64e) | `https://dinaxy148822822-create.github.io/SelectBlocks/` |
| Rootful (iOS 14+, arm64/arm64e) | `https://dinaxy148822822-create.github.io/SelectBlocks/rootful/` |
| Legacy rootful (iOS 12–13, arm64) | `https://dinaxy148822822-create.github.io/SelectBlocks/legacy/` |

Откройте страницу на iPhone, выберите свой вариант и нажмите Sileo или Zebra. Либо вручную добавьте соответствующий адрес в «Источники». Не добавляйте все варианты одновременно. Адрес github.com — это исходники, а не APT-источник.

Источник содержит SelectBlocks из последнего обычного релиза, SelectPacman 1.1.0, SelectFlappy 1.0.3 и SelectChess 1.0.0 — отдельные закреплённые релизы `dinaxy148822822-create/SelectPacman`, `dinaxy148822822-create/SelectFlappy` и `dinaxy148822822-create/SelectChess`, байты которых сверяются с SHA-256 при каждой сборке. Индекс обновляется автоматически при новом релизе SelectBlocks или успешном Build DEB; предусмотрены ручной и ежедневный запуск. Требования iOS берутся из пакетов. Rootless и rootful не взаимозаменяемы.

**Безопасность:** индексы содержат SHA-256/SHA-512 и размещаются по HTTPS, но пока не подписаны GPG. Это не замена криптографической подписи. Не отключайте проверки APT глобально. Если политика вашего клиента требует подпись, этот источник пока не подходит.

### Резервное зеркало

Ветка `apt` того же репозитория остаётся техническим зеркалом для CI-проверки байтов; её можно использовать как запасной источник, если GitHub Pages недоступен:

`https://raw.githubusercontent.com/dinaxy148822822-create/selectblocks/apt/`

Если GitHub (`raw`/Pages) недоступен из вашей сети, используйте CDN-зеркало jsDelivr: `https://cdn.jsdelivr.net/gh/dinaxy148822822-create/selectblocks@sayadev/` (ветка `sayadev` синхронизируется с `apt` при каждой публикации; для rootful/legacy добавьте `rootful/` или `legacy/` в конец).

`repository-health.md` в ветке `apt` содержит результаты живой HTTP/SHA-256 проверки зеркала. Канонический адрес страницы проверяется отдельным шагом после деплоя (`repo/verify_pages.py`). Если `raw.githubusercontent.com` недоступен, используйте основной адрес GitHub Pages.

## English

The canonical APT source URLs are the GitHub Pages URLs in the table above — no `raw.githubusercontent.com` dependency. Open the page on your iPhone, choose the matching variant and tap Sileo or Zebra, or paste its URL into Sources. Do not add all variants simultaneously.

The source indexes SelectBlocks from its latest stable GitHub release plus SelectPacman 1.1.0, SelectFlappy 1.0.3 and SelectChess 1.0.0, separately pinned releases from `dinaxy148822822-create/SelectPacman`, `dinaxy148822822-create/SelectFlappy` and `dinaxy148822822-create/SelectChess` whose bytes are checked against SHA-256 on every build. Publication runs after a new SelectBlocks release or a successful Build DEB workflow, with manual and daily refresh options. Firmware requirements come from the packages themselves.

**Security:** indexes provide SHA-256/SHA-512 hashes over HTTPS, but are not GPG-signed yet. Never disable APT security checks globally. Clients whose policy requires signatures cannot use this unsigned source as-is.

### Fallback mirror

The `apt` branch remains a technical mirror used by CI for byte verification: `https://raw.githubusercontent.com/dinaxy148822822-create/selectblocks/apt/`. Use it only as a fallback when GitHub Pages is unavailable; canonical icon and index links point to GitHub Pages. When GitHub (`raw`/Pages) is blocked by your network, use the jsDelivr CDN mirror: `https://cdn.jsdelivr.net/gh/dinaxy148822822-create/selectblocks@sayadev/` (the `sayadev` branch is synced with `apt` on every publication; append `rootful/` or `legacy/` for those channels). `repository-health.md` on that branch records live HTTP and SHA-256 results for the mirror.

## Technical layout

Each channel has `Release`, `Packages`, `Packages.gz`, `Packages.bz2`, a local `pool/`, icons and a bilingual landing page. All public URLs in the generated index and page use the canonical GitHub Pages base. The build validates DEB metadata, contents, asset size and GitHub SHA-256 digest when present. Old incompatible architectures are not mixed into one index. Failed validation prevents deployment. After deployment, `repo/verify_pages.py` checks live Pages bytes, hashes, every package ID and icons for all three channels; `repo/publish.py` checks the raw `apt` mirror.

### One-time owner setup

1. Open [Settings → Pages](https://github.com/dinaxy148822822-create/SelectBlocks/settings/pages).
2. Set **Build and deployment → Source → GitHub Actions**.
3. Open **Actions → Publish APT Repository → Run workflow**.
4. Wait for successful **build** and **deploy** jobs. The URL can return 404 until then.
