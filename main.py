import os
import sys
import re
from pathlib import Path
import argparse

# Импортируем функции из вашего скрипта
try:
    from audio_info import get_audio_info, print_audio_info
except ImportError:
    print("Ошибка: не могу найти audio_info.py")
    print("Скопируйте этот скрипт в ту же директорию, что и audio_info.py")
    sys.exit(1)

def format_filename_info(file_path, original_filename):
    """
    Получает информацию через ваш скрипт и форматирует для добавления к имени файла
    """
    info = get_audio_info(file_path)
    
    if not info:
        return None
    
    author, title, moods = info
    
    # Убираем расширение из оригинального имени
    original_name = os.path.splitext(original_filename)[0]
    
    # Формируем часть с автором и настроениями
    if moods:
        mood_str = ', '.join(moods)
        return f"{original_name}_ {author} - {title} ({mood_str})"
    else:
        return f"{original_name}_ {author} - {title}"

def sanitize_filename(filename):
    """
    Очищает имя файла от недопустимых символов
    """
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    
    filename = re.sub(r'\s+', ' ', filename)
    return filename.strip()

def batch_rename(directory, recursive=False, dry_run=True):
    """
    Пакетное добавление информации к именам файлов
    """
    directory = os.path.abspath(directory)
    print(f"\n📁 Директория: {directory}")
    print("=" * 80)
    
    # Собираем файлы, используя множество для избежания дубликатов
    audio_files = set()
    pattern = "**/*" if recursive else "*"
    
    for ext in ['*.mp3', '*.wav', '*.MP3', '*.WAV']:
        for file_path in Path(directory).glob(f"{pattern}{ext}"):
            audio_files.add(str(file_path))
    
    # Преобразуем обратно в список для сортировки
    audio_files = sorted(list(audio_files))
    
    print(f"🔍 Найдено уникальных файлов: {len(audio_files)}")
    
    stats = {'renamed': 0, 'skipped': 0, 'errors': 0}
    
    for file_path in audio_files:
        file_path = str(file_path)
        filename = os.path.basename(file_path)
        file_dir = os.path.dirname(file_path)
        
        # Пропускаем файлы, которые уже в нужном формате
        if '(' in filename and ')' in filename and '-' in filename:
            print(f"⏭️  Пропускаем (уже обработан): {filename}")
            stats['skipped'] += 1
            continue
        
        print(f"\n🔄 Обрабатываем: {filename}")
        
        # Получаем новое имя
        new_name_base = format_filename_info(file_path, filename)
        
        if not new_name_base:
            print(f"  ❌ Не удалось прочитать метаданные")
            stats['errors'] += 1
            continue
        
        # Формируем полное новое имя
        ext = os.path.splitext(filename)[1]
        new_filename = sanitize_filename(f"{new_name_base}{ext}")
        new_path = os.path.join(file_dir, new_filename)
        
        # Проверяем, нужно ли переименовывать
        if new_filename == filename:
            print(f"  ➡️  Имя не изменится")
            stats['skipped'] += 1
            continue
        
        print(f"  📝 Новое имя: {new_filename}")
        
        # Проверяем существование файла
        if os.path.exists(new_path) and not dry_run:
            print(f"  ⚠️  Файл уже существует! Добавляем суффикс")
            base, ext = os.path.splitext(new_filename)
            counter = 1
            while os.path.exists(os.path.join(file_dir, f"{base}_{counter}{ext}")):
                counter += 1
            new_filename = f"{base}_{counter}{ext}"
            new_path = os.path.join(file_dir, new_filename)
            print(f"  📝 Используем: {new_filename}")
        
        # Переименовываем
        if not dry_run:
            try:
                os.rename(file_path, new_path)
                print(f"  ✅ Переименовано")
                stats['renamed'] += 1
            except Exception as e:
                print(f"  ❌ Ошибка: {e}")
                stats['errors'] += 1
        else:
            print(f"  🔍 (пробный запуск)")
            stats['renamed'] += 1
    
    print("\n" + "=" * 80)
    print("📊 ИТОГИ:")
    print(f"  ✅ Будет переименовано: {stats['renamed']}")
    print(f"  ⏭️  Пропущено: {stats['skipped']}")
    print(f"  ❌ Ошибок: {stats['errors']}")
    
    if dry_run:
        print("\n⚠️  ПРОБНЫЙ ЗАПУСК. Для реального переименования добавьте --execute")

def main():
    parser = argparse.ArgumentParser(description='Пакетное добавление метаданных к именам аудиофайлов')
    parser.add_argument('directory', nargs='?', default='.',
                       help='Директория для обработки')
    parser.add_argument('-r', '--recursive', action='store_true',
                       help='Обрабатывать поддиректории')
    parser.add_argument('-e', '--execute', action='store_true',
                       help='Реально переименовывать (без флага - пробный запуск)')
    
    args = parser.parse_args()
    
    if not os.path.exists(args.directory):
        print(f"Ошибка: Директория {args.directory} не существует")
        return
    
    batch_rename(args.directory, args.recursive, dry_run=not args.execute)

if __name__ == "__main__":
    main()

