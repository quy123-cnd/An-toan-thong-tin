# Vigenere cipher

# Ci = (Pi + Ki) mod 26
# Trong đó:
# • Pi = chữ gốc
# • Ki = giá trị khóa
# • Ci = chữ sau mã hóa

# Tần suất xuất hiện trung bình của các chữ cái trong tiếng Anh (%)
# dùng làm "tần suất chuẩn" để so sánh khi tấn công thám mã
from math import gcd
from functools import reduce
from Caesar_cipher import ENGLISH_FREQ

def encrypt(text, key):
    result = ""
    key = key.upper()
    j = 0   # con trỏ chạy trên khóa, chỉ tăng khi gặp ký tự chữ cái
 
    for char in text:
        if char.isalpha():
            k = ord(key[j % len(key)]) - ord('A')   # độ dịch lấy từ ký tự khóa hiện tại
 
            if char.isupper():
                i = ord(char) - ord('A')
                encrypted = chr((i + k) % 26 + ord('A'))
            else:
                i = ord(char) - ord('a')
                encrypted = chr((i + k) % 26 + ord('a'))
 
            result = result + encrypted
            j = j + 1
        else:
            result = result + char   # ký tự không phải chữ cái thì giữ nguyên, không nhảy khóa
 
    return result
 
 
def decrypt(text, key):
    result = ""
    key = key.upper()
    j = 0
 
    for char in text:
        if char.isalpha():
            k = ord(key[j % len(key)]) - ord('A')
 
            if char.isupper():
                i = ord(char) - ord('A')
                decrypted = chr((i - k) % 26 + ord('A'))
            else:
                i = ord(char) - ord('a')
                decrypted = chr((i - k) % 26 + ord('a'))
 
            result = result + decrypted
            j = j + 1
        else:
            result = result + char
 
    return result
 
 

 
def index_of_coincidence(text):
   
    letters = [c.upper() for c in text if c.isalpha()]
    n = len(letters)
 
    if n <= 1:
        return 0
 
    freq = {}
    for c in letters:
        freq[c] = freq.get(c, 0) + 1

    total = 0
    for c in freq:
        total += freq[c] * (freq[c] - 1)
 
    ic = total / (n * (n - 1))
    return ic
 

 
def find_key_length(ciphertext, max_len=20):
    
    letters_only = [c for c in ciphertext if c.isalpha()]
    text_upper   = "".join(letters_only).upper()

    # Bước 1: IC cho tất cả key_len 
    ic_scores = {}
    for key_len in range(1, max_len + 1):
        groups = [""] * key_len
        for i, c in enumerate(letters_only):
            groups[i % key_len] += c
        ic_scores[key_len] = sum(index_of_coincidence(g) for g in groups) / key_len

    # ── Bước 2: Kasiski — tìm trigram lặp và tính GCD khoảng cách 
    spacings = []
    for tri_start in range(len(text_upper) - 3):
        trigram = text_upper[tri_start:tri_start + 3]
        pos = tri_start + 3
        while pos <= len(text_upper) - 3:
            found = text_upper.find(trigram, pos)
            if found == -1:
                break
            spacings.append(found - tri_start)
            pos = found + 1

    kasiski_candidates = set()
    if spacings:
        overall_gcd = reduce(gcd, spacings)
        # Liệt kê tất cả ước của GCD trong khoảng [2, max_len]
        for d in range(2, max_len + 1):
            if overall_gcd % d == 0:
                kasiski_candidates.add(d)

    # Bước 3: Chọn key_len
    # Ưu tiên: ứng viên Kasiski có IC cao nhất
    # Fallback: key_len có IC cao nhất trong toàn bộ [1, max_len]
    IC_ENGLISH = 0.067
    IC_THRESHOLD = 0.060   # IC tối thiểu để coi là "giống tiếng Anh"

    if kasiski_candidates:
        # Lọc chỉ giữ ứng viên có IC đủ cao
        valid = [k for k in kasiski_candidates if ic_scores.get(k, 0) >= IC_THRESHOLD]
        if valid:
            # Trong các ứng viên hợp lệ, chọn cái IC gần 0.067 nhất
            best_len = min(valid, key=lambda k: abs(ic_scores[k] - IC_ENGLISH))
            return best_len

    # Fallback: IC thuần — chọn key_len ngắn nhất có IC >= threshold
    # (tránh chọn bội số bằng cách ưu tiên key ngắn)
    candidates_by_ic = sorted(
        range(1, max_len + 1),
        key=lambda k: -ic_scores[k]
    )
    best_ic   = ic_scores[candidates_by_ic[0]]
    threshold = best_ic - 0.012

    for key_len in range(1, max_len + 1):
        if ic_scores[key_len] >= threshold:
            return key_len

    return candidates_by_ic[0]
 




def chi_squared(observed_freq_percent, expected_freq_percent):
    """So sánh tần suất quan sát được với tần suất chuẩn bằng chi-squared (càng nhỏ càng khớp)"""
    chi2 = 0
    for letter in expected_freq_percent:
        observed = observed_freq_percent.get(letter, 0)
        expected = expected_freq_percent[letter]
        chi2 += ((observed - expected) ** 2) / expected
    return chi2
 
 
def break_caesar_shift(text):
    """
    Coi 'text' như một bản mã Caesar (1 nhóm con của Vigenere).
    Thử cả 26 độ dịch k, dịch ngược lại rồi so tần suất với tiếng Anh
    bằng chi-squared, chọn k cho chi-squared nhỏ nhất -> đó là độ dịch
    đúng, cũng chính là 1 ký tự của khóa Vigenere.
    """
    letters = [c.upper() for c in text if c.isalpha()]
    n = len(letters)
 
    best_k = 0
    best_chi2 = float('inf')
 
    for k in range(26):
        shifted_freq = {}
        for c in letters:
            i = (ord(c) - ord('A') - k) % 26
            new_c = chr(i + ord('A'))
            shifted_freq[new_c] = shifted_freq.get(new_c, 0) + 1
 
        shifted_freq_percent = {c: (count / n) * 100 for c, count in shifted_freq.items()}
 
        chi2 = chi_squared(shifted_freq_percent, ENGLISH_FREQ)
 
        if chi2 < best_chi2:
            best_chi2 = chi2
            best_k = k
 
    return best_k
 
 
def crack_vigenere(ciphertext, max_key_len=20):
    
    key_len = find_key_length(ciphertext, max_key_len)
 
    letters_only = [c for c in ciphertext if c.isalpha()]
    groups = ["" for _ in range(key_len)]
 
    for idx, c in enumerate(letters_only):
        groups[idx % key_len] += c
 
    key = ""
    for g in groups:
        k = break_caesar_shift(g)
        key += chr(k + ord('A'))
 
    plaintext = decrypt(ciphertext, key)
    return key, plaintext
 
 


# the vigenere cipher uses a repeating keyword to encrypt each letter by shifting it through the alphabet the longer the keyword the harder it becomes to crack using frequency analysis alone because each letter is encrypted differently depending on its position relative to the keyword length which makes statistical patterns less obvious to the attacker
