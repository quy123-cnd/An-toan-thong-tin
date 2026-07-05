# Playfair cipher
#
# Playfair mã hóa từng CẶP chữ cái (bigram) thay vì từng chữ đơn lẻ.
# Bảng khóa 5×5 chứa 25 chữ cái (I và J được gộp làm một).
#
# Quy tắc mã hóa cặp (A, B):
#   • Cùng hàng   → dịch phải 1 ô (vòng tròn)
#   • Cùng cột    → dịch xuống 1 ô (vòng tròn)
#   • Hình chữ nhật → hoán đổi cột cho nhau (A lấy cột B, B lấy cột A)
#
# Tiền xử lý bản rõ:
#   • Gộp J → I
#   • Chèn 'X' giữa hai chữ giống nhau trong một cặp (aa → ax|a...)
#   • Nếu độ dài lẻ → thêm 'X' vào cuối
 
from Caesar_cipher import ENGLISH_FREQ
import random
import math

 



def load_quadgrams(filename):
    quadgrams = {}
    total = 0

    with open(filename, "r") as f:
        for line in f:
            quad, count = line.split()
            count = int(count)
            quadgrams[quad] = count
            total += count

    for quad in quadgrams:
        quadgrams[quad] = math.log10(quadgrams[quad] / total)

    floor = math.log10(0.01 / total)

    return quadgrams, floor



QUADGRAMS, FLOOR = load_quadgrams("English_quadgrams.txt")





# = XÂY DỰNG BẢNG KHÓA 5×5 
def build_key_square(keyword):
    """
    Tạo bảng 5x5 từ keyword.
    Thứ tự: các chữ trong keyword (không lặp) rồi đến các chữ còn lại theo ABC.
    J được gộp vào I.
    """
    keyword = keyword.upper().replace('J', 'I')
    seen = []
    for ch in keyword:
        if ch.isalpha() and ch not in seen:
            seen.append(ch)
 
    alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ"  # 25 chữ (bỏ J)
    for ch in alphabet:
        if ch not in seen:
            seen.append(ch)
 
    # Chia thành ma trận 5×5
    square = [seen[i*5:(i+1)*5] for i in range(5)]
    return square
 
 
def square_to_index(square):
    """Trả về dict: chữ → (hàng, cột) để tra cứu nhanh."""
    idx = {}
    for r, row in enumerate(square):
        for c, ch in enumerate(row):
            idx[ch] = (r, c)
    return idx
 
 
# TIỀN XỬ LÝ BẢN RÕ 
 
def preprocess(text):
    """
    Chuẩn hóa plaintext trước khi mã hóa:
      1. Chữ hoa, bỏ non-alpha, gộp J → I
      2. Chèn 'X' giữa hai chữ giống nhau trong một cặp
      3. Thêm 'X' cuối nếu độ dài lẻ
    """
    text = text.upper().replace('J', 'I')
    letters = [ch for ch in text if ch.isalpha()]
 
    result = []
    i = 0
    while i < len(letters):
        a = letters[i]
        if i + 1 < len(letters):
            b = letters[i + 1]
            if a == b:          # hai chữ giống nhau → chèn X vào giữa
                result.append(a)
                result.append('X')
                i += 1
            else:
                result.append(a)
                result.append(b)
                i += 2
        else:
            result.append(a)
            result.append('X')  # độ dài lẻ → thêm X cuối
            i += 1
 
    return result   # danh sách chữ cái, luôn có độ dài chẵn
 
 
# == MÃ HÓA 
 
def encrypt_pair(a, b, square, idx):
    """Mã hóa một cặp bigram theo luật Playfair."""
    ra, ca = idx[a]
    rb, cb = idx[b]
 
    if ra == rb:                        # cùng hàng → dịch phải
        return square[ra][(ca + 1) % 5], square[rb][(cb + 1) % 5]
    elif ca == cb:                      # cùng cột → dịch xuống
        return square[(ra + 1) % 5][ca], square[(rb + 1) % 5][cb]
    else:                               # hình chữ nhật → hoán đổi cột
        return square[ra][cb], square[rb][ca]
 
 
def encrypt(text, keyword):
    """
    Mã hóa plaintext bằng Playfair cipher với keyword cho trước.
    Trả về ciphertext (chỉ gồm chữ hoa, không có khoảng trắng).
    """
    square = build_key_square(keyword)
    idx    = square_to_index(square)
    pairs  = preprocess(text)
 
    result = ""
    for i in range(0, len(pairs), 2):
        ec1, ec2 = encrypt_pair(pairs[i], pairs[i+1], square, idx)
        result += ec1 + ec2
 
    return result
 
 
# === GIẢI MÃ 
 
def decrypt_pair(a, b, square, idx):
    """Giải mã một cặp bigram (ngược chiều với mã hóa)."""
    ra, ca = idx[a]
    rb, cb = idx[b]
 
    if ra == rb:                        # cùng hàng → dịch trái
        return square[ra][(ca - 1) % 5], square[rb][(cb - 1) % 5]
    elif ca == cb:                      # cùng cột → dịch lên
        return square[(ra - 1) % 5][ca], square[(rb - 1) % 5][cb]
    else:                               # hình chữ nhật → hoán đổi cột
        return square[ra][cb], square[rb][ca]
 
 
def decrypt(text, keyword):
    """
    Giải mã ciphertext Playfair với keyword đã biết.
    Lưu ý: X chèn thêm lúc mã hóa vẫn còn trong kết quả — cần bỏ thủ công.
    """
    square = build_key_square(keyword)
    idx    = square_to_index(square)
    text   = text.upper().replace('J', 'I')
    letters = [ch for ch in text if ch.isalpha()]
 
    result = ""
    for i in range(0, len(letters) - 1, 2):
        dc1, dc2 = decrypt_pair(letters[i], letters[i+1], square, idx)
        result += dc1 + dc2
 
    return result
 
 
#  PHÂN TÍCH TẦN SỐ BIGRAM 
 
# Tần suất bigram chuẩn của tiếng Anh (‰ — phần nghìn)
# Nguồn: dữ liệu tổng hợp từ nhiều ngữ liệu tiếng Anh
ENGLISH_BIGRAM_FREQ = {
    'TH': 3.56, 'HE': 3.07, 'IN': 2.43, 'ER': 2.05, 'AN': 1.99,
    'RE': 1.85, 'ON': 1.76, 'EN': 1.45, 'AT': 1.49, 'ES': 1.45,
    'ED': 1.45, 'ND': 1.35, 'TO': 1.28, 'OR': 1.13, 'EA': 1.17,
    'TI': 1.34, 'AR': 1.07, 'TE': 1.20, 'NG': 0.89, 'AL': 0.98,
    'IT': 1.12, 'AS': 1.10, 'IS': 1.10, 'HA': 1.07, 'ET': 0.98,
    'SE': 0.93, 'OU': 0.87, 'OF': 0.86, 'NT': 1.57, 'HI': 1.01,
    'VE': 0.86, 'CO': 0.79, 'RA': 0.83, 'LE': 0.80, 'SA': 0.75,
    'DE': 0.74, 'LD': 0.63, 'LY': 0.66, 'IO': 1.31, 'RO': 0.77,
    'RI': 0.73, 'LI': 0.72, 'NE': 0.71, 'LA': 0.71, 'GH': 0.61,
    'NO': 0.73, 'SO': 0.70, 'TA': 0.74, 'EL': 0.67, 'IL': 0.60,
    'ME': 0.79, 'EC': 0.64, 'IC': 0.60, 'FO': 0.62, 'AC': 0.59,
    'BE': 0.72, 'WA': 0.61, 'MA': 0.71, 'ST': 1.05, 'TR': 0.69,
    'PR': 0.64, 'CE': 0.63, 'SI': 0.73, 'OM': 0.70, 'CA': 0.69,
    'CT': 0.58, 'PE': 0.57, 'AD': 0.57, 'TT': 0.53, 'SP': 0.56,
    'HO': 0.62, 'US': 0.65, 'CH': 0.60, 'WH': 0.64, 'EE': 0.56,
}
 
 
def bigram_frequency(text):
    """Đếm tần suất bigram (cặp 2 chữ liên tiếp) trong text."""
    letters = [ch for ch in text.upper() if ch.isalpha()]
    freq = {}
    for i in range(len(letters) - 1):
        bg = letters[i] + letters[i+1]
        freq[bg] = freq.get(bg, 0) + 1
    return freq
 
def score_text(text):
    # Thay vì xóa hoàn toàn X, hãy thử chỉ giữ lại các chữ cái
    # Nếu bản mã giải ra có quá nhiều X, hãy cân nhắc "phạt" điểm các chuỗi có quá nhiều X
    text = "".join(ch for ch in text.upper() if ch.isalpha())
    
    # Rất quan trọng: Nếu bản rõ giải ra có quá nhiều chữ X, 
    # nó thường là dấu hiệu của một bảng khóa sai.
    if text.count('X') / len(text) > 0.2: 
        return -1000 # Phạt nặng các kết quả giải mã ra toàn chữ X
    
    score = 0
    # Cắt văn bản thành các quadgram
    for i in range(len(text) - 3):
        quad = text[i:i+4]
        # Sử dụng FLOOR đã tính toán từ trước (giá trị log rất nhỏ)
        score += QUADGRAMS.get(quad, FLOOR)
        
    return score

 
 
def swap_two_chars(square):
    """Hoán đổi 2 chữ cái ngẫu nhiên trong bảng."""
    flat = [ch for row in square for ch in row]
    i, j = random.sample(range(25), 2)
    flat[i], flat[j] = flat[j], flat[i]
    return [flat[k*5:(k+1)*5] for k in range(5)]
 
 
def swap_two_rows(square):
    """Hoán đổi 2 hàng ngẫu nhiên."""
    s = [row[:] for row in square]
    i, j = random.sample(range(5), 2)
    s[i], s[j] = s[j], s[i]
    return s
 
 
def swap_two_cols(square):
    """Hoán đổi 2 cột ngẫu nhiên."""
    s = [row[:] for row in square]
    i, j = random.sample(range(5), 2)   
    for row in s:
        row[i], row[j] = row[j], row[i]
    return s
 
 
def reverse_square(square):
    """Đảo ngược toàn bộ bảng."""
    flat = [ch for row in square for ch in row]
    flat.reverse()
    return [flat[k*5:(k+1)*5] for k in range(5)]
 
 
def random_mutate(square):
   
    ops = [swap_two_chars, swap_two_chars, swap_two_chars,  # ưu tiên swap char vì đa dạng hơn
           swap_two_rows, swap_two_cols, reverse_square]
    return random.choice(ops)(square)
 
 
def square_to_keyword(square):
    """Chuyển bảng 5×5 trở lại thành chuỗi keyword (25 chữ)."""
    return "".join(ch for row in square for ch in row)
 
 
def crack_playfair(ciphertext, n_restarts=5, n_iterations=10000, verbose=False):
   
    ciphertext_clean = "".join(ch for ch in ciphertext.upper() if ch.isalpha())
 
    best_global_square = None
    best_global_text   = ""
    best_global_score  = float('-inf')
 
    alphabet = list("ABCDEFGHIKLMNOPQRSTUVWXYZ")
 
    for restart in range(n_restarts):
        # Khởi tạo bảng ngẫu nhiên
        perm = alphabet[:]
        random.shuffle(perm)
        current_square = [perm[k*5:(k+1)*5] for k in range(5)]
        current_idx    = square_to_index(current_square)
 
        # Giải mã với bảng hiện tại
        current_plain = _decrypt_with_square(ciphertext_clean, current_square, current_idx)
        current_score = score_text(current_plain)
 
        local_best_square = [row[:] for row in current_square]
        local_best_plain  = current_plain
        local_best_score  = current_score
 

        temp = 10.0
        cooling_rate = 0.99995
        for iteration in range(n_iterations):
            # Sinh bảng láng giềng
            new_square = random_mutate(current_square)
            new_idx    = square_to_index(new_square)
            new_plain  = _decrypt_with_square(ciphertext_clean, new_square, new_idx)
            new_score  = score_text(new_plain)
 

            delta = new_score - current_score
            # Hill climbing thuần: chỉ chấp nhận nếu tốt hơn
            if delta > 0 or random.random() < math.exp(delta / temp):
                current_square = new_square
                current_score = new_score
        
    # Giảm nhiệt độ sau mỗi lần lặp
            temp *= cooling_rate
 
            if new_score > local_best_score:
                local_best_square = [row[:] for row in new_square]
                local_best_score  = new_score
                local_best_plain  = new_plain
 
                if verbose and iteration % 500 == 0:
                    key_str = square_to_keyword(local_best_square)
                    print(f"  [restart {restart+1}, iter {iteration}] score={local_best_score:.2f} key={key_str}")
                    print(f"    plain={local_best_plain[:60]}...")
 
        if local_best_score > best_global_score:
            best_global_score  = local_best_score
            best_global_square = [row[:] for row in local_best_square]
            best_global_text   = local_best_plain
 
        if verbose:
            print(f"[Restart {restart+1}/{n_restarts}] Best score so far: {best_global_score:.2f}")
 
    best_key = square_to_keyword(best_global_square)
    return best_key, best_global_text, best_global_score
 
 
def _decrypt_with_square(ciphertext_letters_only, square, idx):
    """Giải mã nội bộ với bảng khóa trực tiếp (không qua build_key_square)."""
    result = ""
    for i in range(0, len(ciphertext_letters_only) - 1, 2):
        a, b = ciphertext_letters_only[i], ciphertext_letters_only[i+1]
        dc1, dc2 = decrypt_pair(a, b, square, idx)
        result += dc1 + dc2
    return result
 
 

 
def print_square(square):
    """In đẹp bảng khóa 5×5."""
    print("+" + "---+" * 5)
    for row in square:
        print("| " + " | ".join(row) + " |")
        print("+" + "---+" * 5)
 





