import tkinter as tk
from tkinter import ttk
from tkinter import scrolledtext
from tkinter import messagebox

import csv


try:
    from analyzer import Token, preprocess_code, load_keywords, LexicalAnalyzer
except ImportError:
    messagebox.showerror("Hata", "analyzer.py dosyası bulunamadı. Lütfen gui.py ile aynı klasörde olduğundan emin olun.")
    exit()
except Exception as e:
    messagebox.showerror("Hata", f"analyzer.py yüklenirken bir hata oluştu: {e}")
    exit()

class LexerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Lexical Analyzer (Sözcüksel Çözümleyici) Projesi")
        self.root.geometry("1000x700")

        self.last_analyzed_tokens = []

       
        main_frame = ttk.Frame(root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

       
        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill=tk.X, pady=5)
        ttk.Label(top_frame, text="Kaynak Kodu Buraya Yapıştırın:", font=("Helvetica", 12)).pack(anchor="w")

        
        self.code_input_text = scrolledtext.ScrolledText(main_frame, wrap=tk.WORD, height=15, font=("Courier New", 11))
        self.code_input_text.pack(fill=tk.BOTH, expand=True, pady=5)
        
        try:
            with open('test_code.txt', 'r', encoding='utf-8') as f:
                self.code_input_text.insert(tk.END, f.read())
        except FileNotFoundError:
            self.code_input_text.insert(tk.END, "// 'test_code.txt' bulunamadı. Lütfen kodunuzu buraya yazın.")

        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=5)

        
        self.analyze_button = ttk.Button(button_frame, text="KODU ANALİZ ET", command=self.analyze_code)
        
        button_frame.columnconfigure(0, weight=2) 
        self.analyze_button.grid(row=0, column=0, sticky="ew", padx=(0, 5), ipady=5)

        
        self.export_all_button = ttk.Button(button_frame, text="TÜM TOKEN'LARI CSV'YE AKTAR", command=self.export_all_tokens_to_csv)
        button_frame.columnconfigure(1, weight=1) 
        self.export_all_button.grid(row=0, column=1, sticky="ew", padx=(5, 5), ipady=5)

        
        self.export_kw_button = ttk.Button(button_frame, text="ANAHTAR KELİMELERİ CSV'YE AKTAR", command=self.export_keywords_to_csv)
        button_frame.columnconfigure(2, weight=1) 
        self.export_kw_button.grid(row=0, column=2, sticky="ew", padx=(5, 0), ipady=5)

       
        ttk.Label(main_frame, text="Analiz Sonuçları (Token Listesi):", font=("Helvetica", 12)).pack(anchor="w")
        self.results_frame = ttk.Frame(main_frame)
        self.results_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("line", "col", "type", "lexeme")
        self.results_tree = ttk.Treeview(self.results_frame, columns=columns, show="headings")
        self.results_tree.heading("line", text="Satır")
        self.results_tree.heading("col", text="Sütun")
        self.results_tree.heading("type", text="Token Türü")
        self.results_tree.heading("lexeme", text="Lexeme (Değer)")
        self.results_tree.column("line", width=50, anchor="center")
        self.results_tree.column("col", width=50, anchor="center")
        self.results_tree.column("type", width=150)
        self.results_tree.column("lexeme", width=300)

        v_scrollbar = ttk.Scrollbar(self.results_frame, orient=tk.VERTICAL, command=self.results_tree.yview)
        h_scrollbar = ttk.Scrollbar(self.results_frame, orient=tk.HORIZONTAL, command=self.results_tree.xview)
        self.results_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def analyze_code(self):
        
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        self.last_analyzed_tokens = [] 

        
        current_code = self.code_input_text.get("1.0", tk.END)

        
        temp_file_name = "gui_temp_code.txt"
        try:
            with open(temp_file_name, "w", encoding="utf-8") as f:
                f.write(current_code)
        except Exception as e:
            messagebox.showerror("Dosya Yazma Hatası", f"Geçici kod dosyası yazılamadı: {e}")
            return

       
        keywords = load_keywords('keywords.csv')
        if not keywords:
            messagebox.showerror("Hata", "keywords.csv yüklenemedi. Program durduruldu.")
            return

        
        cleaned_code = preprocess_code(temp_file_name)
        if cleaned_code is None:
            messagebox.showerror("Ön İşleme Hatası", f"{temp_file_name} dosyası işlenemedi.")
            return
        
        lexer = LexicalAnalyzer(cleaned_code, keywords)
        tokens = lexer.tokenize()

       
        if not tokens:
            messagebox.showinfo("Bilgi", "Kod analiz edildi ancak hiçbir token bulunamadı.")
            return

        self.last_analyzed_tokens = tokens 

        for token in self.last_analyzed_tokens:
            self.results_tree.insert("", tk.END, values=(token.line, token.col, token.type, token.lexeme))

    
    def export_all_tokens_to_csv(self):
        
        if not self.last_analyzed_tokens:
            messagebox.showwarning("Uyarı", "Dışa aktarılacak bir sonuç yok. Lütfen önce kodu analiz edin.")
            return
        
        output_filename = "analysis_results.csv"

        try:
            with open(output_filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["Satır", "Sütun", "Token Türü", "Lexeme"])
                for token in self.last_analyzed_tokens:
                    writer.writerow([token.line, token.col, token.type, token.lexeme])
            
            messagebox.showinfo("Başarılı", f"Tüm token sonuçları başarıyla '{output_filename}' dosyasına kaydedildi.")
        
        except IOError:
            messagebox.showerror("Dosya Hatası", f"'{output_filename}' dosyası yazma izni yok veya başka bir program tarafından kullanılıyor.")
        except Exception as e:
            messagebox.showerror("Hata", f"CSV dosyası yazılırken bir hata oluştu: {e}")

   
    def export_keywords_to_csv(self):
        """
        'Anahtar Kelimeleri Aktar' butonuna basıldığında çalışır.
        'used_keywords.csv' adında YENİ bir dosyaya SADECE kullanılan anahtar kelimeleri yazar.
        """
        if not self.last_analyzed_tokens:
            messagebox.showwarning("Uyarı", "Dışa aktarılacak bir sonuç yok. Lütfen önce kodu analiz edin.")
            return
        
        
        found_keywords = set()
        for token in self.last_analyzed_tokens:
            if token.type == "KEYWORD":
                found_keywords.add(token.lexeme)
        
        if not found_keywords:
            messagebox.showinfo("Bilgi", "Analiz edilen kodda hiçbir anahtar kelime bulunamadı.")
            return

      
        output_filename = "used_keywords.csv"

        try:
            with open(output_filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                
                writer.writerow(["Kullanılan Anahtar Kelime"])
                
                
                for keyword in sorted(list(found_keywords)):
                    writer.writerow([keyword])
            
            messagebox.showinfo("Başarılı", f"Kullanılan anahtar kelimeler başarıyla '{output_filename}' dosyasına kaydedildi.")
        
        except IOError:
            messagebox.showerror("Dosya Hatası", f"'{output_filename}' dosyası yazma izni yok veya başka bir program tarafından kullanılıyor.")
        except Exception as e:
            messagebox.showerror("Hata", f"CSV dosyası yazılırken bir hata oluştu: {e}")



if __name__ == "__main__":
    app_root = tk.Tk()
    app = LexerApp(app_root)
    app_root.mainloop()