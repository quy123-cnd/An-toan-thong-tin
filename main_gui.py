import customtkinter as ctk
import threading
import sys
import os

# Thêm đường dẫn để import các file cipher
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import Caesar_cipher
import Vigenere_cipher
import Playfair_cipher

# ── Cài đặt giao diện ──
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class CipherApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Cipher Suite — Caesar · Vigenere · Playfair")
        self.geometry("900x680")
        self.minsize(800, 600)
        self.resizable(True, True)

        self._build_layout()

    # ══════════════════════════════════════════
    # BUILD LAYOUT
    # ══════════════════════════════════════════

    def _build_layout(self):
        # Grid chính: sidebar | content
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_content()
        self._build_sidebar()
       

    # ── Sidebar ──
    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=180, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_rowconfigure(10, weight=1)

        # Logo / tiêu đề
        ctk.CTkLabel(
            sidebar, text="🔐 Cipher Suite",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=(28, 4))

        ctk.CTkLabel(
            sidebar, text="Mã hóa & Thám mã",
            font=ctk.CTkFont(size=11), text_color="gray"
        ).grid(row=1, column=0, padx=20, pady=(0, 24))

        ctk.CTkLabel(
            sidebar, text="CHỌN MẬT MÃ",
            font=ctk.CTkFont(size=10, weight="bold"), text_color="gray"
        ).grid(row=2, column=0, padx=20, pady=(0, 8), sticky="w")

        # Buttons chọn mật mã
        self.cipher_buttons = {}
        ciphers = [
            ("Caesar",   "Dịch vị đơn giản",   "caesar"),
            ("Vigenere", "Khóa chuỗi ký tự",   "vigenere"),
            ("Playfair", "Bigram + bảng 5×5",  "playfair"),
        ]

        for i, (name, desc, key) in enumerate(ciphers):
            btn = ctk.CTkButton(
                sidebar,
                text=f"{name}\n{desc}",
                font=ctk.CTkFont(size=12),
                height=55,
                corner_radius=8,
                fg_color="transparent",
                hover_color=("gray75", "gray25"),
                text_color=("gray10", "gray90"),
                anchor="w",
                command=lambda k=key: self.select_cipher(k)
            )
            btn.grid(row=3+i, column=0, padx=12, pady=4, sticky="ew")
            self.cipher_buttons[key] = btn

        # Chọn mặc định Caesar
        self.current_cipher = None
        self.select_cipher("caesar")

    # ── Content area ──
    def _build_content(self):
        self.content = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.content.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        # Tạo 3 panel (chỉ hiện 1 cái)
        self.panels = {
            "caesar":   self._build_caesar_panel(),
            "vigenere": self._build_vigenere_panel(),
            "playfair": self._build_playfair_panel(),
        }

    # ══════════════════════════════════════════
    # CAESAR PANEL
    # ══════════════════════════════════════════

    def _build_caesar_panel(self):
        panel = ctk.CTkFrame(self.content, fg_color="transparent")
        panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(panel, text="Caesar Cipher",
                     font=ctk.CTkFont(size=20, weight="bold")
                     ).grid(row=0, column=0, padx=30, pady=(28, 2), sticky="w")
        ctk.CTkLabel(panel, text="E(x) = (x + k) mod 26",
                     font=ctk.CTkFont(size=12), text_color="gray"
                     ).grid(row=1, column=0, padx=30, pady=(0, 16), sticky="w")

        # Mode tabs
        self.caesar_mode = ctk.StringVar(value="encrypt")
        tab_frame = ctk.CTkFrame(panel, fg_color="transparent")
        tab_frame.grid(row=2, column=0, padx=30, pady=(0, 16), sticky="w")
        for label, val in [("Mã hóa","encrypt"),("Giải mã","decrypt"),("Thám mã","crack")]:
            ctk.CTkRadioButton(tab_frame, text=label, variable=self.caesar_mode,
                               value=val, command=self._caesar_mode_changed
                               ).pack(side="left", padx=10)

        # Input + key
        input_row = ctk.CTkFrame(panel, fg_color="transparent")
        input_row.grid(row=3, column=0, padx=30, sticky="ew")
        input_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(input_row, text="Văn bản đầu vào").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(input_row, text="Khóa k").grid(row=0, column=1, padx=(16,0), sticky="w")

        self.caesar_input = ctk.CTkTextbox(input_row, height=90, corner_radius=8)
        self.caesar_input.grid(row=1, column=0, sticky="ew")

        self.caesar_key_frame = ctk.CTkFrame(input_row, fg_color="transparent")
        self.caesar_key_frame.grid(row=1, column=1, padx=(16,0), sticky="n")
        self.caesar_key = ctk.CTkEntry(self.caesar_key_frame, width=80, placeholder_text="0-25")
        self.caesar_key.insert(0, "3")
        self.caesar_key.pack()

        # Buttons
        btn_row = ctk.CTkFrame(panel, fg_color="transparent")
        btn_row.grid(row=4, column=0, padx=30, pady=12, sticky="w")
        ctk.CTkButton(btn_row, text="▶  Thực hiện", width=130,
                      command=self.run_caesar).pack(side="left")
        ctk.CTkButton(btn_row, text="↕  Hoán đổi", width=120,
                      fg_color="transparent", border_width=1,
                      command=lambda: self._swap(self.caesar_input, self.caesar_result)
                      ).pack(side="left", padx=10)
        ctk.CTkButton(btn_row, text="🗑  Xóa", width=90,
                      fg_color="transparent", border_width=1,
                      command=lambda: self._clear(self.caesar_input, self.caesar_result)
                      ).pack(side="left")

        # Alert
        self.caesar_alert = ctk.CTkLabel(panel, text="", text_color="#f87171",
                                          font=ctk.CTkFont(size=12))
        self.caesar_alert.grid(row=5, column=0, padx=30, sticky="w")

        # Result
        ctk.CTkLabel(panel, text="Kết quả",
                     font=ctk.CTkFont(size=13, weight="bold")
                     ).grid(row=6, column=0, padx=30, pady=(8,4), sticky="w")
        self.caesar_result = ctk.CTkTextbox(panel, height=90, corner_radius=8,
                                             state="disabled")
        self.caesar_result.grid(row=7, column=0, padx=30, sticky="ew")

        # Info cards
        self.caesar_info_frame = ctk.CTkFrame(panel, fg_color="transparent")
        self.caesar_info_frame.grid(row=8, column=0, padx=30, pady=12, sticky="w")
        self.caesar_info_frame.grid_remove()

        self.ci_key_card   = self._make_card(self.caesar_info_frame, "KHÓA ĐOÁN", "—", 0)
        self.ci_match_card = self._make_card(self.caesar_info_frame, "TRẠNG THÁI", "—", 1)

        return panel

    def _caesar_mode_changed(self):
        if self.caesar_mode.get() == "crack":
            self.caesar_key_frame.grid_remove()
        else:
            self.caesar_key_frame.grid()
        self.caesar_info_frame.grid_remove()
        self.caesar_alert.configure(text="")

    def run_caesar(self):
        text = self.caesar_input.get("1.0", "end").strip()
        if not text:
            self.caesar_alert.configure(text="⚠ Vui lòng nhập văn bản.")
            return
        self.caesar_alert.configure(text="")
        mode = self.caesar_mode.get()

        if mode == "crack":
            k, plain = Caesar_cipher.crack_caesar(text)
            self._set_result(self.caesar_result, plain)
            self.caesar_info_frame.grid()
            self._update_card(self.ci_key_card, str(k), "#5b8cff")
            self._update_card(self.ci_match_card, "✓ Thám mã xong", "#34d399")
        else:
            try:
                k = int(self.caesar_key.get())
            except ValueError:
                self.caesar_alert.configure(text="⚠ Khóa phải là số nguyên.")
                return
            out = Caesar_cipher.encrypt(text, k) if mode == "encrypt" else Caesar_cipher.decrypt(text, k)
            self._set_result(self.caesar_result, out)
            self.caesar_info_frame.grid_remove()

    # ══════════════════════════════════════════
    # VIGENERE PANEL
    # ══════════════════════════════════════════

    def _build_vigenere_panel(self):
        panel = ctk.CTkFrame(self.content, fg_color="transparent")
        panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(panel, text="Vigenere Cipher",
                     font=ctk.CTkFont(size=20, weight="bold")
                     ).grid(row=0, column=0, padx=30, pady=(28,2), sticky="w")
        ctk.CTkLabel(panel, text="Ci = (Pi + Ki) mod 26",
                     font=ctk.CTkFont(size=12), text_color="gray"
                     ).grid(row=1, column=0, padx=30, pady=(0,16), sticky="w")

        # Mode
        self.vig_mode = ctk.StringVar(value="encrypt")
        tab_frame = ctk.CTkFrame(panel, fg_color="transparent")
        tab_frame.grid(row=2, column=0, padx=30, pady=(0,16), sticky="w")
        for label, val in [("Mã hóa","encrypt"),("Giải mã","decrypt"),("Thám mã","crack")]:
            ctk.CTkRadioButton(tab_frame, text=label, variable=self.vig_mode,
                               value=val, command=self._vig_mode_changed
                               ).pack(side="left", padx=10)

        # Input + key
        input_row = ctk.CTkFrame(panel, fg_color="transparent")
        input_row.grid(row=3, column=0, padx=30, sticky="ew")
        input_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(input_row, text="Văn bản đầu vào").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(input_row, text="Khóa").grid(row=0, column=1, padx=(16,0), sticky="w")

        self.vig_input = ctk.CTkTextbox(input_row, height=90, corner_radius=8)
        self.vig_input.grid(row=1, column=0, sticky="ew")

        self.vig_key_frame = ctk.CTkFrame(input_row, fg_color="transparent")
        self.vig_key_frame.grid(row=1, column=1, padx=(16,0), sticky="n")
        self.vig_key = ctk.CTkEntry(self.vig_key_frame, width=100, placeholder_text="KEY")
        self.vig_key.pack()

        # Buttons
        btn_row = ctk.CTkFrame(panel, fg_color="transparent")
        btn_row.grid(row=4, column=0, padx=30, pady=12, sticky="w")
        ctk.CTkButton(btn_row, text="▶  Thực hiện", width=130,
                      command=self.run_vigenere).pack(side="left")
        ctk.CTkButton(btn_row, text="↕  Hoán đổi", width=120,
                      fg_color="transparent", border_width=1,
                      command=lambda: self._swap(self.vig_input, self.vig_result)
                      ).pack(side="left", padx=10)
        ctk.CTkButton(btn_row, text="🗑  Xóa", width=90,
                      fg_color="transparent", border_width=1,
                      command=lambda: self._clear(self.vig_input, self.vig_result)
                      ).pack(side="left")

        # Alert
        self.vig_alert = ctk.CTkLabel(panel, text="", text_color="#f87171",
                                       font=ctk.CTkFont(size=12))
        self.vig_alert.grid(row=5, column=0, padx=30, sticky="w")

        # Result
        ctk.CTkLabel(panel, text="Kết quả",
                     font=ctk.CTkFont(size=13, weight="bold")
                     ).grid(row=6, column=0, padx=30, pady=(8,4), sticky="w")
        self.vig_result = ctk.CTkTextbox(panel, height=90, corner_radius=8, state="disabled")
        self.vig_result.grid(row=7, column=0, padx=30, sticky="ew")

        # Info cards
        self.vig_info_frame = ctk.CTkFrame(panel, fg_color="transparent")
        self.vig_info_frame.grid(row=8, column=0, padx=30, pady=12, sticky="w")
        self.vig_info_frame.grid_remove()

        self.vi_keylen_card = self._make_card(self.vig_info_frame, "ĐỘ DÀI KHÓA", "—", 0)
        self.vi_key_card    = self._make_card(self.vig_info_frame, "KHÓA ĐOÁN",   "—", 1)

        return panel

    def _vig_mode_changed(self):
        if self.vig_mode.get() == "crack":
            self.vig_key_frame.grid_remove()
        else:
            self.vig_key_frame.grid()
        self.vig_info_frame.grid_remove()
        self.vig_alert.configure(text="")

    def run_vigenere(self):
        text = self.vig_input.get("1.0", "end").strip()
        if not text:
            self.vig_alert.configure(text="⚠ Vui lòng nhập văn bản.")
            return
        self.vig_alert.configure(text="")
        mode = self.vig_mode.get()

        if mode == "crack":
            key, plain = Vigenere_cipher.crack_vigenere(text)
            self._set_result(self.vig_result, plain)
            self.vig_info_frame.grid()
            self._update_card(self.vi_keylen_card, str(len(key)), "#5b8cff")
            self._update_card(self.vi_key_card, key, "#a78bfa")
        else:
            key = self.vig_key.get().strip()
            if not key:
                self.vig_alert.configure(text="⚠ Vui lòng nhập khóa.")
                return
            out = Vigenere_cipher.encrypt(text, key) if mode == "encrypt" else Vigenere_cipher.decrypt(text, key)
            self._set_result(self.vig_result, out)
            self.vig_info_frame.grid_remove()

    # ══════════════════════════════════════════
    # PLAYFAIR PANEL
    # ══════════════════════════════════════════

    def _build_playfair_panel(self):
        panel = ctk.CTkFrame(self.content, fg_color="transparent")
        panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(panel, text="Playfair Cipher",
                     font=ctk.CTkFont(size=20, weight="bold")
                     ).grid(row=0, column=0, padx=30, pady=(28,2), sticky="w")
        ctk.CTkLabel(panel, text="Bigram — bảng khóa 5×5 (J → I)",
                     font=ctk.CTkFont(size=12), text_color="gray"
                     ).grid(row=1, column=0, padx=30, pady=(0,16), sticky="w")

        # Mode
        self.pf_mode = ctk.StringVar(value="encrypt")
        tab_frame = ctk.CTkFrame(panel, fg_color="transparent")
        tab_frame.grid(row=2, column=0, padx=30, pady=(0,16), sticky="w")
        for label, val in [("Mã hóa","encrypt"),("Giải mã","decrypt"),("Thám mã (Hill Climbing)","crack")]:
            ctk.CTkRadioButton(tab_frame, text=label, variable=self.pf_mode,
                               value=val, command=self._pf_mode_changed
                               ).pack(side="left", padx=10)

        # Input + key
        input_row = ctk.CTkFrame(panel, fg_color="transparent")
        input_row.grid(row=3, column=0, padx=30, sticky="ew")
        input_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(input_row, text="Văn bản đầu vào").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(input_row, text="Keyword").grid(row=0, column=1, padx=(16,0), sticky="w")

        self.pf_input = ctk.CTkTextbox(input_row, height=90, corner_radius=8)
        self.pf_input.grid(row=1, column=0, sticky="ew")

        self.pf_key_frame = ctk.CTkFrame(input_row, fg_color="transparent")
        self.pf_key_frame.grid(row=1, column=1, padx=(16,0), sticky="n")
        self.pf_key = ctk.CTkEntry(self.pf_key_frame, width=110, placeholder_text="KEYWORD")
        self.pf_key.pack()

        # Buttons
        btn_row = ctk.CTkFrame(panel, fg_color="transparent")
        btn_row.grid(row=4, column=0, padx=30, pady=12, sticky="w")
        ctk.CTkButton(btn_row, text="▶  Thực hiện", width=130,
                      command=self.run_playfair).pack(side="left")
        ctk.CTkButton(btn_row, text="🗑  Xóa", width=90,
                      fg_color="transparent", border_width=1,
                      command=lambda: self._clear(self.pf_input, self.pf_result)
                      ).pack(side="left", padx=10)

        # Alert
        self.pf_alert = ctk.CTkLabel(panel, text="", text_color="#f87171",
                                      font=ctk.CTkFont(size=12))
        self.pf_alert.grid(row=5, column=0, padx=30, sticky="w")

        # Result
        ctk.CTkLabel(panel, text="Kết quả",
                     font=ctk.CTkFont(size=13, weight="bold")
                     ).grid(row=6, column=0, padx=30, pady=(8,4), sticky="w")
        self.pf_result = ctk.CTkTextbox(panel, height=90, corner_radius=8, state="disabled")
        self.pf_result.grid(row=7, column=0, padx=30, sticky="ew")

        # Bảng khóa 5x5
        self.pf_square_frame = ctk.CTkFrame(panel)
        self.pf_square_frame.grid(row=8, column=0, padx=30, pady=12, sticky="w")
        self.pf_square_frame.grid_remove()

        ctk.CTkLabel(self.pf_square_frame, text="BẢNG KHÓA 5×5",
                     font=ctk.CTkFont(size=10, weight="bold"), text_color="gray"
                     ).grid(row=0, column=0, padx=16, pady=(12,4), sticky="w")
        self.pf_square_label = ctk.CTkLabel(
            self.pf_square_frame, text="",
            font=ctk.CTkFont(family="Courier", size=14),
            justify="left", text_color="#a78bfa"
        )
        self.pf_square_label.grid(row=1, column=0, padx=16, pady=(0,12), sticky="w")

        # Note
        ctk.CTkLabel(
            panel,
            text="⚠  J được gộp vào I  ·  X có thể được chèn tự động khi mã hóa",
            font=ctk.CTkFont(size=11), text_color="gray"
        ).grid(row=9, column=0, padx=30, pady=(4,0), sticky="w")

        return panel

    def _pf_mode_changed(self):
        if self.pf_mode.get() == "crack":
            self.pf_key_frame.grid_remove()
        else:
            self.pf_key_frame.grid()
        self.pf_square_frame.grid_remove()
        self.pf_alert.configure(text="")

    def run_playfair(self):
        text = self.pf_input.get("1.0", "end").strip()
        if not text:
            self.pf_alert.configure(text="⚠ Vui lòng nhập văn bản.")
            return
        self.pf_alert.configure(text="")
        mode = self.pf_mode.get()

        if mode == "crack":
            self.pf_alert.configure(text="⏳ Đang thám mã (Hill Climbing)... vui lòng chờ",
                                    text_color="#93c5fd")
            self.update()
            def do_crack():
                key, plain, score = Playfair_cipher.crack_playfair(
                    text, n_restarts=8, n_iterations=8000, verbose=False
                )
                self.after(0, lambda: self._playfair_crack_done(key, plain, score))
            threading.Thread(target=do_crack, daemon=True).start()
        else:
            keyword = self.pf_key.get().strip()
            if not keyword:
                self.pf_alert.configure(text="⚠ Vui lòng nhập keyword.", text_color="#f87171")
                return
            if mode == "encrypt":
                out = Playfair_cipher.encrypt(text, keyword)
            else:
                out = Playfair_cipher.decrypt(text, keyword)
            self._set_result(self.pf_result, out)
            self._show_key_square(keyword)

    def _playfair_crack_done(self, key, plain, score):
        self.pf_alert.configure(
            text=f"✓ Thám mã xong  ·  Score: {score:.2f}  ·  Khóa: {key[:20]}...",
            text_color="#34d399"
        )
        self._set_result(self.pf_result, plain)

    def _show_key_square(self, keyword):
        square = Playfair_cipher.build_key_square(keyword)
        lines = ["  ".join(row) for row in square]
        self.pf_square_label.configure(text="\n".join(lines))
        self.pf_square_frame.grid()

    # ══════════════════════════════════════════
    # HELPERS
    # ══════════════════════════════════════════

    def select_cipher(self, name):
        # Đổi màu button sidebar
        if self.current_cipher:
            self.cipher_buttons[self.current_cipher].configure(
                fg_color="transparent",
                font=ctk.CTkFont(size=12)
            )
        self.cipher_buttons[name].configure(
            fg_color=("gray75", "gray25"),
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.current_cipher = name

        # Ẩn panel cũ, hiện panel mới
        for k, panel in self.panels.items():
            if k == name:
                panel.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
            else:
                panel.grid_remove()

    def _set_result(self, textbox, text):
        textbox.configure(state="normal")
        textbox.delete("1.0", "end")
        textbox.insert("1.0", text)
        textbox.configure(state="disabled")

    def _swap(self, input_box, result_box):
        result = result_box.get("1.0", "end").strip()
        if result:
            input_box.delete("1.0", "end")
            input_box.insert("1.0", result)
            self._set_result(result_box, "")

    def _clear(self, input_box, result_box):
        input_box.delete("1.0", "end")
        self._set_result(result_box, "")

    def _make_card(self, parent, label, value, col):
        frame = ctk.CTkFrame(parent, corner_radius=8, width=140)
        frame.grid(row=0, column=col, padx=(0,12), pady=0, sticky="w")
        ctk.CTkLabel(frame, text=label,
                     font=ctk.CTkFont(size=9, weight="bold"), text_color="gray"
                     ).pack(padx=14, pady=(10,2), anchor="w")
        val_label = ctk.CTkLabel(frame, text=value,
                                  font=ctk.CTkFont(size=15, weight="bold"))
        val_label.pack(padx=14, pady=(0,10), anchor="w")
        return val_label

    def _update_card(self, label_widget, text, color):
        label_widget.configure(text=text, text_color=color)


# ══════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════

if __name__ == "__main__":
    app = CipherApp()
    app.mainloop()







