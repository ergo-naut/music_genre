import sys
from wavtoolkit import WavFile

def read_wav_metadata_with_wavtoolkit(file_path):
    """
    Читает и выводит метаданные из WAV-файла, включая LIST INFO chunk.
    """
    try:
        wav = WavFile(file_path)

        print(f"\n=== Метаданные файла: {file_path} ===\n")

        # --- Информация из заголовка ---
        print("📊 Техническая информация:")
        print(f"  • Название (из файла): {wav.filename}")
        print(f"  • Длительность: {wav}")
        # Базовая информация (если есть)
        if hasattr(wav, 'info') and wav.info:
             print(f"  • Частота: {wav.info.sample_rate} Гц")
             print(f"  • Каналы: {wav.info.channels}")
             print(f"  • Бит на семпл: {wav.info.bits_per_sample}")

        # --- Метаданные из INFO chunk (то, что нужно!) ---
        print("\n🏷️ Метаданные из блока INFO:")
        if wav.metadata_info:
            # Словарь для более красивых названий тегов
            tag_names = {
                'INAM': 'Название (INAM)',
                'IART': 'Исполнитель (IART)',
                'IPRD': 'Альбом (IPRD)',
                'ICRD': 'Год (ICRD)',
                'IGNR': 'Жанр (IGNR)',
                'ICMT': 'Комментарий (ICMT)', # Скорее всего, ваш комментарий здесь
                'ICOP': 'Авторские права (ICOP)'
            }
            for code, value in wav.metadata_info.items():
                # Декодируем байты в строку, если нужно
                decoded_value = value.decode('utf-8', errors='ignore') if isinstance(value, bytes) else value
                tag_display_name = tag_names.get(code, f"{code} (неизвестный тег)")
                print(f"  • {tag_display_name}: {decoded_value}")
        else:
            print("  Блок INFO не найден.")

        # --- Метаданные из CART chunk (если есть) ---
        if wav.cart_metadata:
            print("\n📦 Метаданные из блока CART:")
            print(f"  {wav.cart_metadata}")

    except FileNotFoundError:
        print(f"Ошибка: Файл '{file_path}' не найден.")
    except Exception as e:
        print(f"Произошла ошибка при обработке файла: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        file_path = input("Введите путь к WAV-файлу: ")

    read_wav_metadata_with_wavtoolkit(file_path)
