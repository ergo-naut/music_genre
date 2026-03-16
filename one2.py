import sys
from wavtoolkit import WavFile
import re

def get_mood_from_wav(file_path):
    """Быстрое получение значения из WAV-файла"""
    """Автор - Название (Mood1, Mood2, ...)"""
    try:
        wav = WavFile(file_path)

        # Инициализируем переменные
        author = "Unknown"
        title = "Unknown"
        moods = []
        
        # Получаем метаданные из INFO блока
        if wav.metadata_info:
            # Автор (IART)
            if 'IART' in wav.metadata_info:
                author_data = wav.metadata_info['IART']
                author = author_data.decode('utf-8', errors='ignore') if isinstance(author_data, bytes) else str(author_data)
                author = author.strip()
            
            # Название (INAM)
            if 'INAM' in wav.metadata_info:
                title_data = wav.metadata_info['INAM']
                title = title_data.decode('utf-8', errors='ignore') if isinstance(title_data, bytes) else str(title_data)
                title = title.strip()

            # Жанр в комментарии (ICMT)
            if 'ICMT' in wav.metadata_info:
                comment = wav.metadata_info['ICMT']
                if isinstance(comment, bytes):
                    comment = comment.decode('utf-8', errors='ignore')
            
                # Ищем Mood
                mood_match = re.search(r'Mood:\s*([^;]+)', comment)
                if mood_match:
                    mood_text = mood_match.group(1).strip()
                
                    # Разделяем по запятой для разных категорий настроения
                    mood_categories = [m.strip() for m in mood_text.split(',')]
                    
                    for category in mood_categories:
                        # Берем только первую часть до слеша
                        if '/' in category:
                            main_mood = category.split('/')[0].strip()
                            moods.append(main_mood)
                        else:
                            moods.append(category)                

        # Формируем итоговую строку
        if moods:
            mood_str = ', '.join(moods)
            result = f"{author} - {title} ({mood_str})"
        else:
            result = f"{author} - {title}"

        return result

    except Exception as e:
        return f"Ошибка: {e}"
    
    return None



if __name__ == "__main__":
    if len(sys.argv) > 1:
        ganre = get_mood_from_wav(sys.argv[1])
        if ganre:
            print(ganre)
    else:
        print("Укажите путь к WAV-файлу")


