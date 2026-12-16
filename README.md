# Femme Soul Buckshot Edition 1.1.0

![Femme Soule Edition](cover.png)

**[Скачать мод · Download v1.1.0](https://github.com/SnArkIv/Femme-Soul-Buckshot-Edition/releases/download/v1.1.0/Femme-Soul-Buckshot-Edition-1.1.0.zip)** · [English instructions](#english) · [SHA-256](https://github.com/SnArkIv/Femme-Soul-Buckshot-Edition/releases/download/v1.1.0/SHA256SUMS.txt)

An unofficial single-player mod for Buckshot Roulette on Windows x64. English instructions follow the Russian section.

## Скриншоты · Screenshots

<a href="screenshots/01-round.png"><img src="screenshots/01-round.png" width="49%" alt="Round"></a> <a href="screenshots/02-bow.png"><img src="screenshots/02-bow.png" width="49%" alt="Greeting"></a>

<a href="screenshots/05-toast.png"><img src="screenshots/05-toast.png" width="49%" alt="Toast"></a> <a href="screenshots/06-stare.png"><img src="screenshots/06-stare.png" width="49%" alt="Stare"></a>

<a href="screenshots/07-surprise.png"><img src="screenshots/07-surprise.png" width="49%" alt="Surprise"></a> <a href="screenshots/08-victory.png"><img src="screenshots/08-victory.png" width="49%" alt="Victory"></a>

## Установка

**Обновление с 1.1.0.** Распакуйте архив в новую папку и запустите Install.cmd. Старую установку можно оставить до проверки новой версии. Сохранения Steam переносить не нужно.

Во время выбора предметов удерживайте правую кнопку мыши и двигайте мышь, чтобы осмотреть стол или поднять взгляд на Фамм. Поворот ограничен 20° в каждую сторону. Когда вы отпустите кнопку, камера плавно вернётся в исходное положение. Для выбора предмета используйте левую кнопку мыши.

В этой сборке 70 новых русских реплик дилера и 87 вариантов субтитров к голосовым реакциям. Текст написан по ситуации и может отличаться от японской озвучки. Язык меню на него не влияет.

Фамм Суль занимает место дилера за столом. Мод использует 39 анимаций, 299 японских реплик и 21 музыкальную дорожку. Руки и действия с предметами остаются игровыми. Длинные фразы подобраны по ситуации и интонации, поэтому их смысл может отличаться от текста на экране.

1. Установите обе полные игры в Steam. Закройте игры и оставьте Steam открытым.
2. Распакуйте весь ZIP в отдельную папку с правом записи, например D:\Mods\FemmeSoule. Понадобится 3 ГиБ свободного места. Для первой установки нужен интернет.
3. Дважды щёлкните **Install.cmd**. Установщик сам найдёт библиотеки Steam. Если появится запрос пути, укажите корень нужной игры в steamapps\common. Дождитесь сообщения **Ready**.
4. Запускайте мод через **Play.cmd**. Для обычной версии используйте библиотеку Steam. Обе версии используют один профиль игры и сохранения.

Для удаления закройте игру, запустите **Uninstall.cmd** и нажмите Y. Скрипт удалит папки Local и Cache рядом с собой. Оставшиеся файлы установщика можно удалить вместе с отдельной папкой. Для переустановки после удаления запустите Install.cmd ещё раз.

## Совместимость

- Windows 10 или 11 x64 со штатными curl.exe, tar.exe и Windows PowerShell.
- Buckshot Roulette, Steam 2835570, сборка 16736575 (v2.2.0.6).
- PUKEY GODDESS SHOT TRICK / Drunken Goddess Reflux, Steam 4150720, сборка 27263398.
- Одиночная игра и Double or Nothing. Мод запускает отдельную локальную копию игры.
- Установщик проверяет SHA-256 игровых файлов. При сообщении **Unsupported build** проверьте целостность файлов Steam. Для обновлённых версий игр может потребоваться новый релиз мода.
- При сбое загрузки проверьте соединение и повторите запуск. При повреждении Cache\python.zip распакуйте ZIP в новую папку. Для диагностики пригодится текст ошибки из окна установки.

## Что скачивается

Около 150 МБ инструментов в папку Cache. Системный Python и права администратора не нужны. Список адресов и контрольных сумм находится в dependencies.json. Обработка игровых данных выполняется на компьютере игрока. Для публикации используйте исходный ZIP. Папки Local и Cache содержат личную сборку и инструменты.

## English

**Upgrading from 1.1.0.** Extract the ZIP into a new folder and run Install.cmd. You can keep the previous installation until you have tested the new one. Both versions use the same saves.

Hold the right mouse button and move the mouse during item selection to look up or down and turn up to 20° left or right. Release to smoothly return to the original view. Left-click to select. The mod includes 70 Russian dealer lines and 87 contextual Russian captions for Japanese voice cues regardless of menu language.

Femme Soule replaces the dealer at the table with an animated 2D character. The original hands handle the items. The mod uses 39 animations, 299 Japanese voice clips and 21 music tracks. Lines are matched by tone and context and may differ from on-screen text.

1. Install both full Steam games. Close both games and keep Steam open. Supported Windows x64 Steam builds are **Buckshot Roulette 16736575** and **PUKEY GODDESS SHOT TRICK / Drunken Goddess Reflux 27263398**.
2. Extract the complete ZIP into a new writable folder such as D:\Mods\FemmeSoule. Allow 3 GiB free. Use Windows 10 or 11 x64 with curl.exe, tar.exe and Windows PowerShell.
3. Run **Install.cmd**. If prompted, enter the game's root folder inside steamapps\common. Wait for **Ready**. The first install downloads about 150 MB of portable tools with SHA-256 verification. No separate Python installation or elevation is required.
4. Run **Play.cmd** for the mod or launch the original through Steam. Both use the same save profile. Single-player and Double or Nothing are supported.
5. To remove the mod, close the game, run **Uninstall.cmd** and press Y. It removes Local and Cache from this folder. You may then delete the installer folder.

An **Unsupported build** error means the selected game files differ from the tested hashes. Verify the games in Steam. A game update may require a newer mod release. Retry interrupted downloads by running Install.cmd again. For a corrupt Python ZIP, extract the mod to a fresh folder.

## Source and credits

The ZIP contains the source. setup.py locates the apps, checks the supported builds and prepares the tools. unpack.mjs and assets.py process local media. patch_game.py applies the GDScript changes to a staged copy. actor.gd, lines.json and music.gd control the presentation. The installer reads local game files and downloads the dependencies listed in dependencies.json. No game assets are uploaded. Share only the original release ZIP.

Portable tools include Python, Node.js, ooz-wasm, vgmstream, NumPy, SciPy, OpenCV, SoundFile, CFFI, pycparser and typing_extensions. Their respective licenses apply. Game content and names belong to their respective owners. This fan project is unaffiliated with the developers and publishers. AI was used to generate the mod code and publication copy. Character visuals, Japanese voice acting and music come from the user's own game installation.
