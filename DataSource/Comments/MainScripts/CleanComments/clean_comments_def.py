# Import packages
from typing import Literal

import pandas as pd
import emoji
import unicodedata
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path

from tensorboard.compat.tensorflow_stub import flags

# Definition for clean rules
comments_clean_rules = {
    # Check rules - Base
    "CB0": {"enabled": True, "hard": True, "desc": "empty"},
    "CB1": {"enabled": True, "hard": True, "desc": "invalid_word"},     # Covered rule for emoji_only
    # Check rules - Wording
    "CW0": {"enabled": True, "hard": False, "desc": "number_only"},
    "CW1": {"enabled": True, "hard": False, "desc": "alpha_only"},
    "CW2": {"enabled": True, "hard": True, "desc": "short_CN"},         # Covered rules for number/alpha_only
    "CW3": {"enabled": True, "hard": True, "desc": "query_only"},
    "CW4": {"enabled": True, "hard": True, "desc": "quote_only"},
    "CW5": {"enabled": True, "hard": True, "desc": "high_repeat"},
    # Check rules - Mention
    "CM0": {"enabled": True, "hard": False, "desc": "mention_only"},
    "CM1": {"enabled": True, "hard": True, "desc": "mention_with"},     # Covered rule for mention_only
    # Check rules - AI/Robert
    "CA0": {"enabled": True, "hard": True, "desc": "rt_timestamp"},
    "CA1": {"enabled": True, "hard": True, "desc": "rt_keyword"},
    # Check rules - Advertise
    "CD0": {"enabled": True, "hard": True, "desc": "ad_link"},
    "CD1": {"enabled": True, "hard": True, "desc": "ad_bvid"},
    "CD2": {"enabled": True, "hard": False, "desc": "ad_code"},
    "CD3": {"enabled": True, "hard": True, "desc": "ad_code_word"},
    "CD4": {"enabled": True, "hard": True, "desc": "ad_keyword"},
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

# Definition for text normalization
def check_comments(text:str) -> tuple[Literal[False] | bool, str, str]:
    # Set initial value
    is_noise, rules_hit, reason_lst = (False, [], [])
    # Get clean text for further check
    clean_text = CommentsCheckGen.get_clean_text(text)
    # Loop check rules and perform check
    for ID, rule in comments_clean_rules.items():
        # Check enabled parameter
        if not rule['enabled']: continue
        # Get function name
        func_name = f'check_rule_{ID.lower()}'
        # Check whether function exist
        check_func = getattr(CommentsCheckRules, func_name, None)
        # Check status of function
        if callable(check_func):
            # Call the function to check
            matched, reason = check_func(text, clean_text)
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
class CommentsCheckGen:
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
    @lru_cache(maxsize=5)
    def get_ad_codes(text, clean_text):
        r"""
        # Pattern rule - ad_code
        # 1. Find 5/6 length ad codes with positions using finditer
        # 1a. (?<![A-Z0-9])         -> Before: none upper letters and numbers
        # 1b. (?=[0-9]*[A-Z])       -> Lookahead: must have one letter
        # 1c. [A-A0-9]{5}           -> Match: letters/numbers, length 5
        # 1d. (?![A-Z0-9])          -> After: none letters/numbers
        # 2. Check ad codes list to exclude special case
        # 2a. TESLA/APPLE           -> Maintained in excl list
        # 2b. ^\d+                  -> Start with digit (one or more)
        # 2c. (kw|km|kw|.|.)$       -> End with kw/km/kwh/nm/..
        """
        # Set initial value
        ad_codes_val = []
        # Check clean text
        if not clean_text:
            # Convert to clean text (only 0-9a-z)
            clean_text = CommentsCheckGen.get_clean_text(text)
        # Prepare pattern rules
        pattern = r'(?<![a-zA-Z0-9])(?=[0-9]*[A-Z])[A-Z0-9]{5}(?![a-zA-Z0-9])'
        # Find all ad codes from original text
        ad_codes = re.findall(pattern, text)
        # Remove duplicate ad codes
        ad_codes = list(set(ad_codes))
        # Check ad codes list
        if ad_codes:
            # Prepare new pattern for ad codes
            pattern_ad = "|".join(ad_codes)
            # Find ad codes with positions from clean text
            ad_codes_ref = list(re.finditer(pattern_ad, clean_text))
            # Check refind result
            if ad_codes_ref:
                # Prepare pattern rules - Exclude
                pattern_excl = CommentsCheckGen.get_words_compile('ad_code_excl.txt')
                # Loop ad codes
                for ad_code in ad_codes_ref:
                    # Check whether codes in excluding list
                    if pattern_excl.match(ad_code.group()):
                        # Continue
                        continue
                    # Append to new list
                    ad_codes_val.append(ad_code)
        # Return ad codes
        return ad_codes_val

    @staticmethod
    @lru_cache(maxsize=None)
    def get_words_compile(file):
        r"""
        # Definition for words load and RE compile
        # 1. maxsize=None       -> No limit for cache
        # 2. Read words from text file
        # 3. Prepare RE compile for loaded words
        """
        # Get file path
        file_path = rf'Rules\{file}'
        # Check path exist or not
        if not Path(file_path).exists():
            # Return empty group -  Never match
            return re.compile(r'(?!)')
        # Open text file for line reading
        with open(file_path, 'r', encoding='utf-8') as f:
            # Get words list
            words = [
                # Remove space for each lines
                line.strip() for line in f
                # Check if not space and not comment line
                if line.strip() and line.strip()[0] != '#'
            ]
        # Check words list
        if not words:
            # Return empty group -  Never match
            return re.compile(r'(?!)')
        # Prepare pattern string
        pattern = "|".join(words)
        # Compile pattern string and return
        return re.compile(pattern, flags=re.IGNORECASE)

# Class definition for comments check rules
class CommentsCheckRules:
    """
    # Class definition for comments check rules.
    """

    @staticmethod
    def check_rule_cb0(text, clean_text=None):
        """
        # Check rule - empty
        """
        # Return check result
        return not text, None

    @staticmethod
    def check_rule_cb1(text, clean_text=None):
        """
        # Check rule - invalid_word
        """
        # Check text existing but clean text empty - possible symbol only
        if text and not clean_text:
            # Return True
            return True, None
        # Return False
        return False, None

    @staticmethod
    def check_rule_cw0(text, clean_text=None):
        r"""
        # Check rule - number_only
        # 1. Only have numbers: [0-9]
        # 2. Minimum length: 3
        """
        # Prepare pattern rules
        pattern = r'[0-9]{3,}'
        # Match text object for pure alpha letters
        if re.fullmatch(pattern, clean_text):
            # Return True
            return True, None
        # Return False
        return False, None

    @staticmethod
    def check_rule_cw1(text, clean_text=None):
        r"""
        # Check rule - alpha_only
        # 1. Only have letters: [a-zA-Z]
        # 2. Minimum length: 3
        """
        # Prepare pattern rules
        pattern = r'[a-zA-Z]{3,}'
        # Match text object for pure alpha letters
        if re.fullmatch(pattern, clean_text):
            # Return True
            return True, None
        # Return False
        return False, None

    @staticmethod
    def check_rule_cw2(text, clean_text=None):
        r"""
        # Check rule - short_CN
        # 1. Match non-Chinese: ^\u4e00-\u9fa5
        # 2. Check length of clean text
        """
        # Prepare pattern
        pattern = r'[^\u4e00-\u9fa5]'
        # Replace with pattern
        clean_text = re.sub(pattern, '', clean_text)
        # Check text length less than 2
        if len(clean_text) <= 3:
            # Return True
            return True, None
        # Return False
        return False, None

    @staticmethod
    def check_rule_cw3(text, clean_text=None):
        r"""
        # Check rule - query_only
        # 1. Remove emotions from text
        # 1a. \[[^\[\]]{1,20}\]     -> Emotions like [Doge] (20 chars inside)
        # 1b. strip()               -> Remove spaces before and after
        # 2. Match the clean text
        # 2a. .{0,20}               -> Any chars with length 0-20
        # 2b. (\?|？)$              -> Ending with ? or ？
        """
        # Prepare pattern rules
        pattern_emo = r'\[[^\[\]]{1,20}\]'
        # Prepare clean text
        clean_text = re.sub(pattern_emo, '', text).strip()
        # Prepare pattern rules
        pattern = r'.{0,20}(\?|？)$'
        # Match pattern from clean text
        if re.match(pattern, clean_text):
            # Return True
            return True, None
        # Return False
        return False, None

    @staticmethod
    def check_rule_cw4(text, clean_text=None):
        r"""
        # Check rule - quote_only
        # 1. Prepare pattern rule
        # 1a. (?:\s*()\s*)+         -> Start or end with zero or more spaces for group
        # 1b. ()+                   -> One or more groups occuring
        # 1c. (?:《[^》\n]*》)       -> Zero or more chars between 《》, similar for [] and 【】
        # 2. Full match the original text
        """
        # Prepare pattern
        pattern = r'(?:\s*(?:《[^》\n]*》|【[^】\n]*】|\[[^\]\n]*\])\s*)+'
        # Full match with original text
        if re.fullmatch(pattern, text):
            # Return True
            return True, None
        # Return False
        return False, None

    @staticmethod
    def check_rule_cw5(text, clean_text=None):
        r"""
        # Check rule - highly repeat
        1. Count chars for most common
        2. Check percent: most common / total chars
        3. Check rules: repeat words in together
        3a. (.{1,10})       -> Capture group any 1-5 chars (non-lazy)
        3b. \1              -> First matched for reference
        3c. \1{1,}          -> First match repeat >= 1 times (total repeat >= 2 times)
        4. Check percent: repeat words / total length
        """
        # Check text length more than 4
        if len(clean_text) >= 4:
            # Get counter
            counter = Counter(clean_text)
            # Count the most chars from text
            most_char, count = counter.most_common(1)[0]
            # Calculate count percentage
            most_char_pec = count / len(clean_text)
            # Check count percentage >= 0.75
            if most_char_pec >= 0.75:
                # Return True
                return True, f'CW5(most_char={most_char},most_char_pec={most_char_pec})'
            # Prepare pattern
            pattern = r'(.{1,10})\1{1,}'
            # Search text for pattern
            search_rel = re.finditer(pattern, clean_text)
            # Get repeat words list
            overlap_words = [word.group(0) for word in search_rel]
            # Calculate repeat words length
            overlap_words_len = sum(len(word) for word in overlap_words)
            # Calculate repeat words percentage
            overlap_words_pec = overlap_words_len / len(clean_text)
            # Check percentage
            if overlap_words_pec >= 0.75:
                # Get repeat words string
                overlap_words_str = ','.join(overlap_words)
                # Return True
                return True, f'CW5(overlap_words_pec={overlap_words_pec}, overlap_words_str={overlap_words_str})'
            # Get total unique chars
            total_unique_chars = len(set(clean_text))
            # Get total repeat chars
            total_repeat_chars = sum(1 for count in counter.values() if count > 1)
            # Calculate percentage
            repeat_chars_pec = total_repeat_chars / total_unique_chars
            # Check percentage
            if repeat_chars_pec >= 0.75:
                # Return True
                return True, f'CW5(repeat_chars_pec={repeat_chars_pec}'
        # Return False
        return False, None

    @staticmethod
    def check_rule_cm0(text, clean_text=None):
        r"""
        # Check rule - mention_only
        # 1. Prepare pattern rules
        # 1a. (?:\s*()\s*)          -> Start or end with one or more spaces
        # 1b. ()+                   -> One or more group occuring
        # 1c. [\w\u4e00-\u9fa5-]    -> Chinese/letters/numbers/_/+
        # 1d. {1,20}                -> Length 1-20
        """
        # Prepare pattern rules
        pattern = r'(?:\s*(?:@[\w\u4e00-\u9fa5-]{1,20})\s*)+'
        # Match text object for mention(@) only
        if re.fullmatch(pattern, text):
            # Return True
            return True, None
        # Return matched result
        return False, None

    @staticmethod
    def check_rule_cm1(text, clean_text=None):
        r"""
        # Check rule - mention_with
        # 1. ?<![a-zA-Z0-9_]        -> No letters/numbers/_ before
        # 2. [\w\u4e00-\u9fa5-]     -> Chinese/letters/numbers/_/+
        # 3. {1,20}                 -> Length 1-20
        # 4. ?![\w\u4e00-\u9fa5-]   -> No Chinese/letters/numbers/_/- after
        """
        # Prepare pattern rules
        pattern = r'(?<![a-zA-Z0-9_])@[\w\u4e00-\u9fa5-]{1,20}(?![\w\u4e00-\u9fa5-])'
        # Search original text for mention(@)
        search_rel = re.search(pattern, text)
        # Match text object with mention(@)
        if search_rel:
            # Get mentioned chars
            mention = search_rel.group()
            # Return True
            return True, f'CM1(mention={mention})'
        # Return matched result
        return False, None

    @staticmethod
    def check_rule_ca0(text, clean_text=None):
        r"""
        # Check rule - AI/Robert timestamp
        # 1. Prepare pattern for regex
        # 1a. (?:\[|【)?         -> Start group for [ or【 (zero or one)
        # 1b. \d{1,2}:\d{2}     -> Time string like mm:ss or m:ss
        # 1c. (?::\d{2})?       -> Time string for additional ss (zero or one)
        # 1d. (?:\]|】)?         -> End group for ] or 】 (zero or one)
        # 2. Find all matched timestamps within original text
        # 3. Check counts of matched timestamps
        # 3a. threshold = 3     -> if greater or equal as 3, then True
        """
        # Prepare pattern
        pattern = r'(?:\[|【)?\d{1,2}:\d{2}(?::\d{2})?(?:\]|】)?'
        # Find all matched string from original text
        matched_ts = re.findall(pattern, text)
        # Get length of matched ts
        matched_ts_ct = len(matched_ts)
        # Check result length
        if matched_ts_ct >= 3:
            # Return true
            return True, f'CA0(matched_ts_ct={matched_ts_ct})'
        # Return matched result
        return False, None

    @staticmethod
    def check_rule_ca1(text, clean_text=None):
        r"""
        # Check rule - AI/Robert keywords
        # 1. Get keywords from buffered function
        # 2. Check whether clean text contain the words
        """
        # Convert to lower
        clean_text = text.lower()
        # Get pattern string for ad code words
        words_pattern = CommentsCheckGen.get_words_compile(r'robert_keywords.txt')
        # Search keywords within clean text
        search_rel = words_pattern.search(clean_text)
        # Check whether text contains words or not
        if search_rel:
            # Get matched keyword
            keyword = search_rel.group()
            # Return True
            return True, f'CA1(keyword={keyword})'
        # Return matched result
        return False, None

    @staticmethod
    def check_rule_cd0(text, clean_text=None):
        r"""
        # Check rule - ad_link
        # 1. https?://\S+  -> Match http:// or https:// started link
        # 2. www\.\S+      -> Match www. started link
        """
        # Prepare pattern rules
        pattern = r'(?:https?://\S+|www\.\S+)'
        # Check clean text
        if re.search(pattern, text, flags=re.IGNORECASE):
            # Return True
            return True, None
        # Return matched result
        return False, None

    @staticmethod
    def check_rule_cd1(text, clean_text=None):
        r"""
        # Check rule - ad_bvid
        # 1. ?<![a-zA-Z0-9]     -> Non letter/number before
        # 2. BV[0-9A-Za-z]{10}  -> Match BV code
        # 3. ?![a-zA-Z0-9]      -> Non letter/number after
        """
        # Prepare pattern rules
        pattern = r'(?<![a-zA-Z0-9])BV[0-9A-Za-z]{10}(?![a-zA-Z0-9])'
        # Search BVID from original text
        search_rel = re.search(pattern, text, flags=re.IGNORECASE)
        # Check search result
        if search_rel:
            # Get BVID from group
            video_id =  search_rel.group()
            # Return True
            return True, f'CD1(video_id={video_id})'
        # Return matched result
        return False, None

    @staticmethod
    def check_rule_cd2(text, clean_text=None):
        r"""
        # Check rule - ad_code
        # Get matched codes from general function
        """
        # Get ad codes match object from general function
        ad_codes_ref = CommentsCheckGen.get_ad_codes(text, clean_text)
        # Check result
        if ad_codes_ref:
            # Get ad codes conversion list
            ad_codes = list(ad_code_ref.group() for ad_code_ref in ad_codes_ref)
            # Convert to string
            ad_codes_str = str(','.join(ad_codes))
            # Return True
            return True, f'CD2(ad_codes_str={ad_codes_str})'
        # Return matched result
        return False, None

    @staticmethod
    def check_rule_cd3(text, clean_text=None):
        r"""
        # Check rule - ad_code_word
        # 1. Get ad codes from buffered function
        # 2. Check whether code unique and text length less than 5
        # 3. Check context around ad codes with the words
        # 3a. window_size       -> Context length before and after code
        # 3b. window_context    -> Get context for window start and end
        # 3c. Check whether context contain any of code words
        """
        # Get ad codes from buffer functions
        ad_codes = CommentsCheckGen.get_ad_codes(text, clean_text)
        # Check ad codes list
        if ad_codes:
            # Get ad codes count and text length
            ad_codes_ct, clean_text_len = (len(ad_codes), len(clean_text))
            # Check whether unique code and text length less than 6
            if ad_codes_ct == 1 and clean_text_len <= 5:
                # Return True
                return True, f'CD3(ad_codes_ct={ad_codes_ct},clean_text_len={clean_text_len})'
            # Else if length less than 26
            elif clean_text_len <= 25:
                # Set windows size
                windows_size = 10
                # Get pattern string for ad code words
                words_pattern = CommentsCheckGen.get_words_compile(r'ad_code_words.txt')
                # Loop all matched ad codes
                for ad_code in ad_codes:
                    # Get start and end index
                    start_idx = ad_code.start()
                    end_idx = ad_code.end()
                    # Calculate windows start and end positions (avoid over range)
                    window_start = max(0, start_idx - windows_size)
                    window_end = min(len(clean_text), end_idx + windows_size)
                    # Get context window from start to end
                    window_context = clean_text[window_start:window_end]
                    # Search keywords from context window
                    search_rel = words_pattern.search(window_context)
                    # Check search result
                    if search_rel:
                        # Get keyword from group
                        keyword = search_rel.group()
                        # Return True
                        return True, f'CD3(keyword={keyword})'
        # Return matched result
        return False, None

    @staticmethod
    def check_rule_cd4(text, clean_text=None):
        r"""
        # Check rule - ad_keyword
        # 1. Get keywords from buffered function
        # 2. Check whether clean text contain the words
        """
        # Convert to lower
        clean_text = clean_text.lower()
        # Get pattern string for ad code words
        words_pattern = CommentsCheckGen.get_words_compile(r'ad_keywords.txt')
        # Search keyword from clean text
        search_rel = words_pattern.search(clean_text)
        # Check search result
        if search_rel:
            # Get keyword from group
            keyword = search_rel.group()
            # Return True
            return True, f'CD4(keyword={keyword})'
        # Return matched result
        return False, None