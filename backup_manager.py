def save_backup(post_id , text):
    file_name = f"backup_{post_id}.html"
    with open(file_name, 'w', encoding='utf-8') as f:
        f.write(text)