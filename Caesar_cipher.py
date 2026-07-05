# Caesar cipher
#  E(x) = (x + k) mod 26

# bảng mã ASCII: A = 65, B = 66, C = 67, ..., Z = 90
#                a = 97, b = 98, c = 99, ..., z = 122


def encrypt(text, k):
    result = "" 
    
    for char in text:
        if char.isalpha():
            if char.isupper():
                i = ord(char) - ord('A')   # giả sử là "c" 67 - 65 = 2
            else:
                i = ord(char) - ord('a')                 # 99 - 97 = 2
            
            encrypted = chr((i + k) % 26 + ord('A')) if char.isupper() else chr((i + k) % 26 + ord('a'))
            result = result + encrypted

        else:
            result = result + char
    return result


def decrypt(text, k):   
    return encrypt(text, -k)
    

def frequency_analysis(text):

    freq = {}

    for char in text:

        if char.isalpha():

            char = char.upper()

            if char in freq:
                freq[char] += 1
            else:
                freq[char] = 1

    return freq

# Tần suất chuẩn các chữ cái trong tiếng Anh (%)
ENGLISH_FREQ = {
    'A': 8.167, 'B': 1.492, 'C': 2.782, 'D': 4.253, 'E': 12.702,
    'F': 2.228, 'G': 2.015, 'H': 6.094, 'I': 6.966, 'J': 0.153,
    'K': 0.772, 'L': 4.025, 'M': 2.406, 'N': 6.749, 'O': 7.507,
    'P': 1.929, 'Q': 0.095, 'R': 5.987, 'S': 6.327, 'T': 9.056,
    'U': 2.758, 'V': 0.978, 'W': 2.360, 'X': 0.150, 'Y': 1.974,
    'Z': 0.074
}
 
 
def chi_squared_score(text):
 
    freq = frequency_analysis(text)
    total = sum(freq.values())
 
    if total == 0:
        return float('inf')
 
    score = 0
    for letter in ENGLISH_FREQ:
        observed_percent = (freq.get(letter, 0) / total) * 100
        expected_percent = ENGLISH_FREQ[letter]
        score += ((observed_percent - expected_percent) ** 2) / expected_percent
 
    return score
 
 
def guess_key_chi_squared(text):
 
    best_key = 0
    best_score = float('inf')
 
    for k in range(26):
        candidate = decrypt(text, k)
        score = chi_squared_score(candidate)
 
        if score < best_score:
            best_score = score
            best_key = k
 
    return best_key
 
 
# Hàm tổng hợp: tự thám mã hoàn chỉnh, không cần biết khóa trước
def crack_caesar(ciphertext, method="chi2"):
 
 
    k = guess_key_chi_squared(ciphertext)
    plaintext = decrypt(ciphertext, k)
 
    return k, plaintext
 

# hello my friend how are you today
# i love studying cryptography every day
# this cipher is easy to break with frequency analysis
# computer security is important for protecting private information online

# encryption is the process of converting readable information into coded text so unauthorized users cannot understand the original message
# jshwduynts nx ymj uwthjxx tk htsajwynsl wjfifgqj nsktwrfynts nsyt htiji yjcy xt zsfzymtwneji zxjwx hfssty zsijwxyfsi ymj twnlnsfq rjxxflj



# The weather is beautiful today.
# Ymj bjfymjw nx gjfzynkzq ytifd.   

