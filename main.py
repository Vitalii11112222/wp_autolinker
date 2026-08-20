import sys
import requests
from backup_manager import save_backup
from sitemap_parser import get_all_urls
from text_analyzer import key_word_search, replace_keyword_with_link
from wp_api import get_post_text, get_post_id_by_url

# Настройки лимитов перелинковки
MAX_LINKS_PER_POST = 3  # Максимальное количество НОВЫХ ссылок, которое можно добавить в одну статью Б

# Функция отправки обновленного контента обратно в WordPress
def update_post_text(site_url, post_id, new_text, username, app_password):
    url = f"{site_url}/wp-json/wp/v2/posts/{post_id}"
    payload = {"content": new_text}
    
    response = requests.post(
        url, 
        json=payload, 
        auth=(username, app_password)
    )
    
    if response.status_code in [200, 201]:
        print(f"   [ОК] Статья {post_id} (Запись) успешно обновлена!")
        return True
    elif response.status_code == 404:
        url = f"{site_url}/wp-json/wp/v2/pages/{post_id}"
        response = requests.post(
            url, 
            json=payload, 
            auth=(username, app_password)
        )
        if response.status_code in [200, 201]:
            print(f"   [ОК] Статья {post_id} (Страница) успешно обновлена!")
            return True

    print(f"   [ОШИБКА] Не удалось обновить статью {post_id}. Код: {response.status_code}")
    return False

def main():
    if len(sys.argv) < 4:
        print("Ошибка! Запуск должен быть в формате:")
        print('python main.py "URL_сайта" "логин" "пароль_приложения"')
        sys.exit(1)

    site_url = sys.argv[1]
    username = sys.argv[2]
    app_password = sys.argv[3]
    
    print(f" Начинаем работу с сайтом: {site_url}")
    all_urls = get_all_urls(site_url)
    print(f" Найдено ссылок для проверки: {len(all_urls)}")
    print(f"Список ссылок: {all_urls}\n")
    
    # Словарь для отслеживания количества добавленных ссылок в каждую статью Б.
    # Ключ - post_id, значение - количество уже вставленных ссылок.
    links_added_tracker = {}
    
    for link in all_urls:
        link_id = get_post_id_by_url(site_url, link)
        if link_id is None:
            continue
            
        print(f"--- Обрабатываем ссылку (Статья А): {link} ---")
        
        # Генерируем компактный ключевик (первые 2 слова из слага)
        link_url = link
        slug = link.strip('/').split('/')[-1]
        slug_words = slug.split('-')
        short_words = slug_words[:2] 
        keyword = " ".join(short_words)
        
        print(f" Сгенерирован компактный ключевик для поиска: '{keyword}'")
        
        for dest_link in all_urls:
            if link == dest_link:
                continue
                
            post_id = get_post_id_by_url(site_url, dest_link)
            
            if post_id is None:
                print("    [Пропуск] Не удалось получить ID (возможно, это главная страница).")
                continue
                
            # Инициализируем счетчик для статьи Б, если её еще нет в трекере
            if post_id not in links_added_tracker:
                links_added_tracker[post_id] = 0
                
            # Проверяем, не превысили ли мы лимит ссылок для этой статьи Б
            if links_added_tracker[post_id] >= MAX_LINKS_PER_POST:
                print(f"    [ПРОПУСК] Статья {post_id} уже забита ссылками (Достигнут лимит {MAX_LINKS_PER_POST} шт.).")
                continue
                
            post_text = get_post_text(site_url, post_id, username, app_password)
            
            print(f"   Ищем слово '{keyword}' в тексте статьи {post_id}...")
            if key_word_search(post_text, keyword):
                print(f"    [НАШЛИ!] Слово '{keyword}' найдено в статье {post_id}. Начинаем замену...")
                
                save_backup(post_id, post_text)
                
                # Заменяем только ПЕРВОЕ вхождение ключевика (чтобы не спамить)
                # Для этого в функцию replace_keyword_with_link мы передаем count=1 (если твоя функция внутри это поддерживает)
                try:
                    update_text = replace_keyword_with_link(post_text, keyword, link_url, count=1)
                except TypeError:
                    # Если твоя функция в text_analyzer еще не принимает аргумент count, 
                    # она отработает как обычно, но в будущем её можно будет подправить.
                    update_text = replace_keyword_with_link(post_text, keyword, link_url)
                
                # Отправляем на сайт
                if update_post_text(site_url, post_id, update_text, username, app_password):
                    # Если обновление прошло успешно, увеличиваем счетчик ссылок для этой статьи Б
                    links_added_tracker[post_id] += 1
                    print(f"    [ИНФО] Всего новых ссылок в статье {post_id}: {links_added_tracker[post_id]}/{MAX_LINKS_PER_POST}")
            else:
                print(f"    [Мимо] Совпадений не найдено.")

if __name__ == "__main__":
    main()