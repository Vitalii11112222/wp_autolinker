import requests
from bs4 import BeautifulSoup

def get_all_urls(site_url):
    # WordPress по умолчанию создает sitemap по адресу /wp-sitemap.xml
    # Но на всякий случай проверяем, передали ли нам чистый домен или уже ссылку на xml
    if not site_url.endswith('.xml'):
        sitemap_url = site_url.rstrip('/') + '/wp-sitemap.xml'
    else:
        sitemap_url = site_url

    print(f" Пытаемся прочитать карту сайта: {sitemap_url}")
    
    try:
        response = requests.get(sitemap_url)
        soup = BeautifulSoup(response.text, 'xml')
        urls_tags = soup.find_all("loc")
        
        clean_urls = []
        
        for tag in urls_tags:
            url = tag.text
            
            # Если это ссылка на другую XML карту (Sitemap Index в WordPress)
            if url.endswith('.xml'):
                # Нам интересны только посты (posts-post) и страницы (posts-page).
                # Категории (taxonomies) и авторов (users) обычно перелинковывать не нужно.
                if 'posts-post' in url or 'posts-page' in url:
                    print(f"   Найдена вложенная карта: {url}. Сканируем её...")
                    # Рекурсивно вызываем эту же функцию для вложенного XML
                    sub_urls = get_all_urls(url)
                    clean_urls.extend(sub_urls)
            else:
                # Если это обычная страница, просто добавляем её в список
                clean_urls.append(url)
                
        # Возвращаем только уникальные ссылки, убирая дубли
        return list(set(clean_urls))
        
    except Exception as e:
        print(f" Ошибка при чтении карты сайта: {e}")
        return []