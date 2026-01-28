from config import settings


class SQLQueries:
    """Коллекция SQL запросов для WordPress БД"""

    GET_POST_BY_ID = f"""
        SELECT ID, post_title, post_content, post_status, post_author, post_date, post_modified
        FROM {settings.table_posts}
        WHERE ID = %s
    """

    COUNT_POSTS_BY_TITLE = f"""
        SELECT COUNT(*) as post_count 
        FROM {settings.table_posts}
        WHERE post_title = %s
    """

    GET_USER_BY_ID = f"""
        SELECT ID, user_login, user_email, user_nicename 
        FROM {settings.table_users}
        WHERE ID = %s
    """

    GET_USER_BY_EMAIL = f"""
        SELECT ID, user_login, user_email 
        FROM {settings.table_users}
        WHERE user_email = %s
    """

    COUNT_USERS_BY_EMAIL = f"""
        SELECT COUNT(*) as user_count 
        FROM {settings.table_users}
        WHERE user_email = %s
    """

    GET_USER_META = f"""
        SELECT meta_key, meta_value 
        FROM {settings.table_usermeta}
        WHERE user_id = %s AND meta_key IN %s
    """

    GET_USER_CAPABILITIES = f"""
        SELECT meta_value 
        FROM {settings.table_usermeta}
        WHERE user_id = %s AND meta_key = 'wp_capabilities'
    """

    INSERT_POST = """
        INSERT INTO wp_posts (
            post_author, post_date, post_date_gmt, post_content, post_title, 
            post_excerpt,
            post_status, comment_status, ping_status, post_name, 
            to_ping, pinged,
            post_modified, post_modified_gmt, post_content_filtered, post_parent, guid, menu_order, 
            post_type, post_mime_type, comment_count
        ) VALUES (
            1, NOW(), NOW(), %s, %s, 
            '', -- post_excerpt
            %s, 'open', 'open', %s, 
            '', '', -- to_ping, pinged
            NOW(), NOW(), '', 0, '', 0, 
            'post', '', 0
        )
    """

    INSERT_USER = """
        INSERT INTO wp_users (
            user_login, user_pass, user_nicename, user_email, 
            user_registered, display_name
        ) VALUES (
            %s, MD5(%s), %s, %s, NOW(), %s
        )
    """

    DELETE_POST_BY_ID = "DELETE FROM wp_posts WHERE ID = %s"
    DELETE_USER_BY_ID = "DELETE FROM wp_users WHERE ID = %s"
