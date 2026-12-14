# FORESTER-10 — расчёт v03 для уклонов и разножки

Это самостоятельное продолжение сохранённой модели v02. Аппаратная геометрия и назначенные массы взяты из `../base_machine_spec.json`; диапазон поиска задан в `../terrain_spec.json`. Исходный комплект v02 не изменяется. Подробные формулы, результаты проверок и ограничения находятся в [METHOD_RU.md](METHOD_RU.md).

## Запуск готового JAR

Команды ниже выполняются из корня `forester_v03_terrain`. Нужна Java 17 или новее. Контрольный запуск проверяет одну выбранную позу по всей дискретной траектории, не повторяя поиск:

```bash
java -jar analysis/target/forester-terrain-0.3.0.jar base_machine_spec.json terrain_spec.json rerun_checks checks
```

Режимы:

| Режим | Результат |
|---|---|
| `checks` | Один контрольный цикл ровной площадки; `control_probe.json` |
| `baseline` | 13 уклонов для дерева 20 м / 0,25 м; поиск поз, полные выбранные траектории, пять сравнений |
| `mass` | Сканирование масс на ровной площадке для высот 12, 16, 20, 22 м |
| `all` | `baseline` и `mass` за один запуск; итоговые численные невязки всего расчёта |

Например, полное воспроизведение в отдельной папке:

```bash
java -jar analysis/target/forester-terrain-0.3.0.jar base_machine_spec.json terrain_spec.json rerun_all all
```

Не указывайте сохранённую папку `results` при проверке воспроизводимости: с её геометрическими файлами связаны отдельные CAD-проверки и отчёт. Полный перебор существенно дольше режима `checks`.

## Сборка

В поставленном окружении сборка выполнена через Java Compiler API из JDK 21 с целевым байткодом Java 17. Maven здесь не запускался. `Build.java` компилирует три исходных класса и создаёт исполняемый JAR:

```bash
java analysis/Build.java analysis/src analysis/target/forester-terrain-0.3.0.jar
```

Для окружения с Maven также приложен `analysis/pom.xml`:

```bash
mvn -f analysis/pom.xml package
```

Имя Maven-артефакта — `analysis/target/forester-mechanics-0.3.0.jar`. Эта альтернативная команда документирована, но не была выполнена при выпуске. `analysis/build_validation.json` фиксирует фактическую сборку, SHA-256 исходников/JAR и сравнение контрольного запуска из классов с запуском JAR.

## Структура

- `src/ForesterAnalysis.java` — неизменённая копия финального ядра v02: векторы, IK, массы, руки, ноги, JSON/CSV.
- `src/TerrainAnalysis.java` — фактическая постановка v03: направления гравитации, разножка, поиск поз, траектории и сбор результатов.
- `src/ContactFoundation.java` — контакт двух прямоугольных стоп без растягивающего давления; точные интегралы по отсечённым многоугольникам.
- `plot_results.py` — построение трёх графиков из готовых JSON, без повторного расчёта механики.

Главные выходы: `baseline_summary.json`, `flat_model_and_stance_comparison.json`, `mass_envelope.json/csv`, `selected_poses.json`, `selected_trajectories.json`, `search_candidates.json/csv` и `numeric_checks.json`. Значения `other_constraints_pass` и `mechanical_constraints_pass` относятся только к указанным математическим проверкам. Геометрия всех поз, полное отпускание дерева на склоне, конструкция зажима и ходьба этим флагом не подтверждаются.
