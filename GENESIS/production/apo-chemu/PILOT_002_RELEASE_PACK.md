# PILOT_002_RELEASE_PACK — EP002 «Почему мыльный пузырь переливается цветами?» v1.0.0

Дата: 2026-12-18 · Роль: release_producer (ворота G7 apo-chemu-002) · механизм сборки: scripts/real_video_engine.py

## 1. Состав релиза (все файлы проверены ffprobe/открытием)

| № | Артефакт | Файл | Проверка |
|---|---|---|---|
| 1 | Мастер 16:9 | assets/release/ep002/ep002_master_16x9_v1.mp4 | 260.000 c, 1920×1080@25, h264+aac 48к |
| 2 | Финальное сведение | assets/release/ep002/ep002_final_mix_v1.wav | 260.00 c, пик 0.88, I=−19.48 LUFS |
| 3 | Субтитры RU | assets/subtitles/ep002/ep002_captions_ru_v1.srt | 30 блоков, из фактических окон дублей |
| 4 | Шорт 9:16 full | assets/release/ep002/ep002_shorts_9x16_full_v1.mp4 | весь эпизод, кроп safe-zone |
| 5 | Шорт 9:16 hook | assets/release/ep002/ep002_shorts_9x16_hook_v1.mp4 | 0–42.5 c |
| 6 | Шорт 9:16 discovery | assets/release/ep002/ep002_shorts_9x16_discovery_v1.mp4 | 82–162.5 c |
| 7 | Обложка | assets/release/ep002/ep002_thumb_1280x720_v1.jpg | 1280×720 |
| 8 | Стемы | assets/release/ep002/stems/*.wav | dialogue / effects / music, 260 c |
| 9 | QC-доказательства | assets/release/ep002/qc/ | 12 файлов (ffprobe, flash, loudness, gaps, stems, contact sheet, QC-отчёты) |
| 10 | Хеши | assets/release/ep002/SHA256SUMS_release.txt | 17 артефактов |
| 11 | Аниматик (скретч) | assets/video/ep002/animatic_scratch_v1.mp4 | 260.000 c, тег «АНИМАТИК» |

## 2. Целостность

SHA256SUMS_release.txt фиксирует хеши всех артефактов релиза. Арт-кэш (art_manifest.json) фиксирует промпты и sha256 всех ключевых кадров — сборка воспроизводима контрактом episodes/apo-chemu-002.json.

## 3. Публикация

- GitHub Release: тег ep002-v1.0.0 (мастер + шорты + субтитры + обложка + манифест).
- YouTube/площадки: загрузка — за владельцем канала; made_for_kids review перед публикацией; субтитры готовы к загрузке как CC.
- Хвост-хук «Следующая миссия: поймать свет!» стыкуется с EP003 (сверено с EPISODE_003_SCREENPLAY_v1.md).

## 4. Дорожная карта после релиза

G7 EP002 PASS → 20/24 ворот линии А (released_episodes: 2). Следующий фокус — EP003 «Почему небо голубое?» (G4 звук не начат; песня «Синий-синий свет» — композиторское задание).
