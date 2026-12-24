# Голос Лазаря: три фіналісти

Оригінали кандидатів (не змінювати): `../voice_search/out/2_qwen_C6.mp3`,
`5_qwen_A9.mp3`, `7_supertonic_M2.mp3`.

## Паспорт голосу

| Кандидат | Чим задається голос | Модель, ліцензія |
|---|---|---|
| №2 C6 | `refs/qwen_C6.wav` + його текст | Qwen3-TTS 1.7B VoiceDesign, Apache 2.0 |
| №5 A9 | `refs/qwen_A9.wav` + його текст | Qwen3-TTS 1.7B VoiceDesign, Apache 2.0 |
| №7 M2 | вбудований пресет `M2` | Supertonic 3, OpenRAIL-M |

Версії, на яких перевірено (CPU): torch 2.16.0, transformers 4.57.3,
qwen-tts 0.1.1, supertonic 1.3.1, VoiceDesign ревізія `5ecdb673`.

## Файли в out/

Репліка: «Я всё видел. Ты вернулся сюда ночью, один, и думал, что никто не узнает. Зря.»

| Файл | Дубль (seed) |
|---|---|
| 2_C6_1_calm / 2_tense / 3_cold / 4_aggr | 1 / 3 / 2 / 2 |
| 5_A9_1_calm / 2_tense / 3_cold / 4_aggr | 4 / 1 / 3 / 3 |
| 7_M2_1_calm / 2_tense / 3_cold / 4_aggr | 1 / 1 / 1 / 2 |

На тому самому комп'ютері й тих самих версіях той самий seed дає той самий
файл. На іншому залізі дубль може відрізнятися, голос задає зразок, а не seed.

## Запуск

    python make_qwen.py ПАПКА_VoiceDesign     # дублі Qwen у raw/
    python make_supertonic.py                 # Supertonic у raw/
