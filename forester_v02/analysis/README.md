# Расчётная часть FORESTER-10 v02

Механика реализована на Java 17+, сборка описана Maven. Внешних зависимостей у Java-программы нет. Исходный код, файл спецификации и все результаты включены в комплект.

## Запуск готового JAR

Из корня папки forester_v02:

~~~shell
java -jar analysis/target/forester-mechanics-0.2.0.jar design_spec.json results
~~~

Программа читает все проектные параметры, заново выбирает позы и перезаписывает расчётные JSON/CSV. Она не меняет спецификацию. Поле input_sha256 позволяет проверить соответствие расчёта входным данным.

## Сборка Maven

Из папки analysis при установленном JDK 17+ и Maven:

~~~shell
mvn package
~~~

В среде подготовки Maven и отдельный исполняемый javac отсутствовали. Готовый JAR фактически собран штатным Java Compiler API и проверен запуском Java; запуск Maven здесь не заявляется. Классы имеют формат Java 17 (major version 61).

Резервная сборка без Maven:

~~~shell
java Compile.java src/ForesterAnalysis.java target/classes
~~~

Полная резервная сборка исполняемого JAR из папки analysis:

~~~shell
java BuildJar.java src/ForesterAnalysis.java target/forester-mechanics-0.2.0.jar
~~~

Java 17+ также умеет выполнить исходник без предварительной сборки:

~~~shell
java analysis/src/ForesterAnalysis.java design_spec.json results
~~~

## Файлы результатов

- summary.json — сводка, лимиты и ограничения.
- tree_cases.csv — размеры и массы деревьев, нагрузки, зазоры и результаты проверок.
- mass_schedule.csv и stage_summary.csv — развесовка по трём этапам комплектации.
- pose_sweep.json / .csv — дискретный цикл каждого молодого дерева.
- cad_poses.json — общие с CAD координаты суставов, пил, дерева и центров масс.
- posture_diagnostics.json — сравнение позы по одной досягаемости с выбранной рабочей позой.
- sensitivity_cases.json — границы массы/ЦМ и внутреннее усилие протяжки.
- young_capture_cut_cases.json — верхняя масса плюс реакция реза во время захвата.
- stress_cases.json — уклоны и дополнительные сценарии базового дерева.
- felling_cases.json — крупное дерево без переноса его веса на машину.
- numerical_checks.json — невязки уравнений и геометрии.

Подробные формулы и физические ограничения находятся в METHOD_RU.md. Программа проверяет концепцию и не выпускает паспортную диаграмму грузоподъёмности.

plot_results.py создаёт графики из уже рассчитанных JSON. Python используется только для оформления графиков; все числа механики вычислены Java-программой. CAD и PDF имеют собственные скрипты воспроизведения в соседних папках.
