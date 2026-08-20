import requests

def get_post_text(site_url, post_id, username, app_password):
    # Добавляем ?context=edit и авторизацию, чтобы получить сырые блоки, а не отрендеренный HTML
    headers = {'User-Agent': 'Mozilla/5.0'}
    full_url = f"{site_url}/wp-json/wp/v2/posts/{post_id}?context=edit"
    response = requests.get(full_url, auth=(username, app_password), headers=headers)
    
    if response.status_code == 404:
        full_url = f"{site_url}/wp-json/wp/v2/pages/{post_id}?context=edit"
        response = requests.get(full_url, auth=(username, app_password), headers=headers)
        
    data = response.json()
    
    # Забираем сырой (raw) контент со всеми блоками и спец-разметкой
    return data['content']['raw']

def get_post_id_by_url(site_url, post_url):
    slug = post_url.strip('/').split('/')[-1]
    
    if not slug or slug == site_url.split('//')[-1].rstrip('/'):
        return None
        
    response = requests.get(f"{site_url}/wp-json/wp/v2/posts?slug={slug}")
    data = response.json()
    
    if isinstance(data, list) and len(data) > 0:
        return data[0]["id"]
        
    response = requests.get(f"{site_url}/wp-json/wp/v2/pages?slug={slug}")
    data = response.json()
    
    if isinstance(data, list) and len(data) > 0:
        return data[0]["id"]
    
    return None
