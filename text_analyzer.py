def key_word_search(text, keyword):
    # Обрезаем последние 2 символа для более гибкого поиска (падежи, окончания)
    short_keyword = keyword[:-2].lower()
    clean_text = text.lower()
    
    if short_keyword in clean_text:
        return True
    return False

def replace_keyword_with_link(text, keyword, link_url, count=1):
    html_link = f'<a href="{link_url}">{keyword}</a>'
    
    # Используем третий аргумент метода replace, чтобы ограничить количество замен.
    # По умолчанию count=1, то есть заменится только САМОЕ ПЕРВОЕ вхождение ключа в статье Б.
    new_text = text.replace(keyword, html_link, count)
    return new_text