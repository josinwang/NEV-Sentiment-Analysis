# Import packages
import pandas as pd
import emoji
import unicodedata
import re
from functools import lru_cache
from pathlib import Path
import CarComments.DataBase.Python.imp_db_def as dbd


# SQL Definition - select brands
sql_select_brands = r'''
    SELECT cb.brand_name 
        FROM main.car_brands AS cb
        WHERE cb.is_active = TRUE
        UNION ALL
        SELECT ca.alias_name 
            FROM main.car_alias AS ca
            WHERE ca.alias_type = 'B';
'''


# SQL Definition - select series
sql_select_series = r'''
    SELECT cs.series_name
        FROM main.car_series AS cs
            INNER JOIN main.car_brands AS cb
                    ON cs.brand_id = cb.brand_id
            WHERE cb.is_active = TRUE
        UNION ALL
        SELECT ca.alias_name 
            FROM main.car_alias as ca
            WHERE ca.alias_type = 'S';
'''


# Definition for clean rules
videos_clean_rules = {
    # Check rules - Base
    "VB0": {"enabled": True, "hard": True, "desc": "less_review"},
    # Check rules - Car brand & series
    "VC0": {"enabled": True, "hard": True, "desc": "no_brand_series"},
    # Check rules - Advertise
    "VD0": {"enabled": True, "hard": True, "desc": "ad_cl_review"},
    "VD1": {"enabled": False, "hard": True, "desc": "ad_keyword"},
}


# Definition for text normalization
def normalize_text(text):
    # Check text
    if pd.isna(text): return ''
    # Convert text to string
    text = str(text)
    # Point 1 - Unicode standalization
    text = unicodedata.normalize("NFKC", text)
    # Point 2 - Replace emoji Unicode to avoid noise for RE
    text = emoji.replace_emoji(text, replace='')
    # Point 3 - Remove zero-width and hidden control characters
    text = re.sub(r'[\u200B-\u200D\uFEFF\u2060-\u206F\x00-\x1F\x7F]', '', text)
    # Point 4 - Replace /Tab /n special characters to space
    text = re.sub(r'[\r\n\t]+', ' ', text)
    # Point 5 - Replace multiple spaces to one space
    text = re.sub(r'\s+', ' ', text).strip()
    # Return normalized text
    return text


# Definition for filling car brands
def fill_brands(row, db_connect):
    # Get compiled brands pattern
    brands_reg = VideosCheckGen.get_words_compile(db_connect=db_connect, sql=sql_select_brands)
    # Find all matched brands from title
    brands_list = brands_reg.findall(row['title'])
    # Append all matched brands from description
    brands_list.extend(brands_reg.findall(row['description']))
    # Append all matched brands from tags
    brands_list.extend(brands_reg.findall(row['tags']))
    # Remove duplicate brands
    brands_list = list(set(brands_list))
    # Combine to brands string
    brands_str = ','.join(brands_list)
    # Return brands
    return brands_str


# Definition for filling car brands
def fill_series(row, db_connect):
    # Get compiled brands pattern
    series_reg = VideosCheckGen.get_words_compile(db_connect=db_connect, sql=sql_select_series)
    # Find all matched brands from title
    series_list = series_reg.findall(row['title'])
    # Append all matched brands from description
    series_list.extend(series_reg.findall(row['description']))
    # Append all matched brands from tags
    series_list.extend(series_reg.findall(row['tags']))
    # Remove duplicate brands
    series_list = list(set(series_list))
    # Combine to brands string
    series_str = ','.join(series_list)
    # Return brands
    return series_str


# Definition for text normalization
def check_videos(row):
    # Set initial value
    is_noise, rules_hit, reason_lst = (False, [], [])
    # Loop check rules and perform check
    for ID, rule in videos_clean_rules.items():
        # Check enabled parameter
        if not rule['enabled']: continue
        # Get function name
        func_name = f'check_rule_{ID.lower()}'
        # Check whether function exist
        check_func = getattr(VideosCheckRules, func_name, None)
        # Check status of function
        if callable(check_func):
            # Call the function to check
            matched, reason = check_func(row)
            # Check matched result
            if matched:
                # Append rules hit
                rules_hit.append(ID)
                # Check reason not None
                if reason:
                    # Append reason list
                    reason_lst.append(reason)
                # Check hard parameter
                if rule['hard']:
                    # Fill noise and then break
                    is_noise = True; break
    # Join rules hit to string
    rules_hit_str = str(','.join(rules_hit))
    # Join reason list to string
    reason_str = str('|'.join(reason_lst))
    # Return check result as tuple
    return is_noise, rules_hit_str, reason_str


# Class definition for comments check cache
class VideosCheckGen:
    """
    # Class definition for comments check cache
    """

    @staticmethod
    def get_clean_text(text):
        r"""
        # Definition to get clean text
        # 1. Remove BILI emoji characters
        # 1a. Match []: \[\]
        # 2b. Non [] within []:  ^\[\]
        # 3c. Length allowed: {1,20}
        # 2. Only keep Chinese/Letter/Number
        # 2a. Letter and numbers: a-zA-Z0-9
        # 2b. Chinese characters: \u4e00-\u9fa5
        # 2c. Non letters/numbers/Chines: ^
        """
        # Fill clean text
        clean_text = text
        # Check text object
        if text:
            # Prepare pattern rules
            pattern_emo = r'\[[^\[\]]{1,20}\]'
            # Prepare clean text
            clean_text = re.sub(pattern_emo, '', text)
            # Prepare pattern rules
            pattern_exwd = r'[^a-zA-Z0-9\u4e00-\u9fa5]'
            # Prepare clean text
            clean_text = re.sub(pattern_exwd, '', clean_text).strip()
        # Return clean text
        return clean_text


    @staticmethod
    @lru_cache(maxsize=None)
    def get_words_compile(file=None, db_connect=None, sql=None):
        r"""
        # Definition for words load and RE compile
        # 1. maxsize=None       -> No limit for cache
        # 2. Read words from text file or DB SQL
        # 3. Prepare RE compile for loaded words
        """
        # Check given file
        if file:
            # Get file path
            file_path = rf'Rules\{file}'
            # Check path exist or not
            if Path(file_path).exists():
                # Open text file for line reading
                with open(file_path, 'r', encoding='utf-8') as f:
                    # Get words list
                    words = [
                        # Remove space for each lines
                        line.strip() for line in f
                        # Check if not space and not comment line
                        if line.strip() and line.strip()[0] != '#'
                    ]
        # Check DB connection and SQL
        elif db_connect and sql:
            # Get brand name list
            words = db_connect.execute(sql).df().iloc[:,0].tolist()
        # Check words list
        if words:
            # Sort words by length (descending)
            words = sorted(words, key=len, reverse=True)
            # Escape words
            words = [re.escape(w) for w in words]
            # Prepare pattern string
            pattern = "|".join(words)
            # Compile pattern string and return
            return re.compile(pattern, flags=re.IGNORECASE)
        # Else
        else:
            # Return empty group -  Never match
            return re.compile(r'(?!)')


# Class definition for comments check rules
class VideosCheckRules:
    """
    # Class definition for comments check rules.
    """

    @staticmethod
    def check_rule_vb0(row):
        """
        # Check rule - less review
        """
        # Check clean review count less than 10
        if row['cl_review_ct'] <= 10:
            # Return True
            return True, None
        # Return False
        return False, None

    @staticmethod
    def check_rule_vc0(row):
        """
        # Check rule - No car brand and series
        """
        # Check clean review count less than 10
        if not row['brands'] and not row['series']:
            # Return True
            return True, None
        # Return False
        return False, None

    @staticmethod
    def check_rule_vd0(row):
        """
        # Check rule - ad_cl_review
        """
        # Calculate percentage of clean review
        cl_review_pec = row['cl_review_ct'] / row['top_review_ct']
        # Check percentage threshold
        if cl_review_pec <= 0.6:
            # Return True
            return True, f'VD0(cl_review_pec={cl_review_pec:.2f})'
        # Return False
        return False, None

    @staticmethod
    def check_rule_vd1(row):
        r"""
        # Check rule - ad_keyword
        # 1. Get keywords from buffered function
        # 2. Check whether clean text contain the words
        """
        # Get video title
        title = row['title']
        # Get pattern string for ad code words
        words_pattern = VideosCheckGen.get_words_compile(r'ad_keywords.txt')
        # Search keyword from clean text
        search_rel = words_pattern.search(title)
        # Check search result
        if search_rel:
            # Get keyword from group
            keyword = search_rel.group()
            # Return True
            return True, f'VD1(keyword={keyword})'
        # Return matched result
        return False, None