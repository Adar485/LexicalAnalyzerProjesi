import re
import sys 
class Token:
    
    def __init__(self, token_type, lexeme, line, col):
        self.type = token_type
        self.lexeme = lexeme
        self.line = line
        self.col = col

    def __repr__(self):
      
        
        return (f"  [Satır {self.line: >2}, Sütun {self.col: >2}] "
                f"-> Tür: {self.type: <15} | Değer: '{self.lexeme}'")




def preprocess_code(file_path):
   
    print(f"--- {file_path} dosyasındaki kod ön işleniyor... ---")
    
    definitions = {}
    clean_code_lines = []
    in_multi_line_comment = False

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line_number, line in enumerate(f, 1):
                processed_line = line
                
                if in_multi_line_comment:
                    end_comment_index = processed_line.find("*/")
                    if end_comment_index != -1:
                        processed_line = processed_line[end_comment_index + 2:]
                        in_multi_line_comment = False
                    else:
                        continue 
                
                processed_line = processed_line.split('//', 1)[0]
                
                while "/*" in processed_line:
                    start_comment_index = processed_line.find("/*")
                    end_comment_index = processed_line.find("*/", start_comment_index + 2)
                    
                    if end_comment_index != -1:
                        processed_line = processed_line[:start_comment_index] + processed_line[end_comment_index + 2:]
                    else:
                        processed_line = processed_line[:start_comment_index]
                        in_multi_line_comment = True
                        break
                
                processed_line = processed_line.strip()

                if processed_line.startswith("#define"):
                    parts = processed_line.split(None, 2) 
                    if len(parts) == 3:
                        key = parts[1]
                        value = parts[2]
                        definitions[key] = value
                        
                    continue 
                
                elif processed_line.startswith("#include"):
                   
                    continue

                for key, value in definitions.items():
                    processed_line = re.sub(r'\b' + re.escape(key) + r'\b', value, processed_line)

                if processed_line:
                    clean_code_lines.append(processed_line)

        print("--- Ön İşleme Tamamlandı ---")
        
        final_code = "\n".join(clean_code_lines)
        return final_code

    except FileNotFoundError:
        print(f"HATA: {file_path} dosyası bulunamadı.")
        return None
    except Exception as e:
        print(f"Bir hata oluştu: {e}")
        return None




def load_keywords(csv_path):
    """
    keywords.csv dosyasını okur ve anahtar kelimeleri bir 'set' (küme) olarak döndürür.
    'Set' kullanmak, bir kelimenin anahtar kelime olup olmadığını kontrol etmeyi hızlandırır.
    """
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            keywords = set(line.strip() for line in f if line.strip())
            print(f"--- Anahtar kelimeler yüklendi ({len(keywords)} adet) ---")
            return keywords
    except FileNotFoundError:
        print(f"HATA: {csv_path} dosyası bulunamadı.")
        sys.exit(1)




class LexicalAnalyzer:
    """
    DFA mantığıyla kaynak kodu karakter karakter işler ve token listesi üretir.
    """
    def __init__(self, source_code, keywords):
        self.source_code = source_code 
        self.keywords = keywords     
        self.tokens = []             
        
        
        self.position = 0             
        self.line = 1                 
        self.col = 1                  

    def tokenize(self):
        """
        Kodun tamamını analiz eder ve token listesini döndürür.
        """
        while not self._is_at_end():
            char = self._peek()
            
            
            if char.isspace():
                self._advance()
                continue
            
            
            if char.isalpha() or char == '_':
                self._process_identifier_or_keyword()
                continue
                
            
            if char.isdigit():
                self._process_number()
                continue
            
            
            if char == '"':
                self._process_string_literal()
                continue
                
            
            if char in "+-*/=!<>&|":
                self._process_operator()
                continue
            
            
            if char in "();{},.": 
                start_col = self.col
                self._advance() 
                self._add_token("SEPARATOR", char, self.line, start_col)
                continue
                
            
            start_col = self.col
            self._advance()
            print(f"UYARI: Satır {self.line}, Sütun {start_col} -> Tanımsız karakter: '{char}'")
            self._add_token("ERROR", char, self.line, start_col)

        
        self._add_token("EOF", "EOF", self.line, self.col)
        return self.tokens

    

    def _add_token(self, token_type, lexeme, line, col):
        """Token listesine yeni bir token ekler."""
        self.tokens.append(Token(token_type, lexeme, line, col))

    def _is_at_end(self):
        """Kodun sonuna gelip gelmediğimizi kontrol eder."""
        return self.position >= len(self.source_code)

    def _peek(self):
        """Mevcut karaktere bakar (tüketmez)."""
        if self._is_at_end():
            return '\0' 
        return self.source_code[self.position]

    def _peek_next(self):
        """Sonraki karaktere bakar (tüketmez)."""
        if self.position + 1 >= len(self.source_code):
            return '\0'
        return self.source_code[self.position + 1]

    def _advance(self):
        """
        Bir karakter ilerler, sayaçları günceller ve tüketilen karakteri döndürür.
        """
        if self._is_at_end():
            return '\0'
            
        char = self.source_code[self.position]
        self.position += 1
        
        if char == '\n':
            self.line += 1
            self.col = 1
        else:
            self.col += 1
            
        return char

    def _process_identifier_or_keyword(self):
        """Harf/Alt çizgi ile başlayan bir kelimeyi okur."""
        lexeme = ""
        start_col = self.col
        
        
        while (self._peek().isalnum() or self._peek() == '_'):
            lexeme += self._advance()
            
        
        if lexeme in self.keywords:
            self._add_token("KEYWORD", lexeme, self.line, start_col)
        else:
            self._add_token("IDENTIFIER", lexeme, self.line, start_col)

    def _process_number(self):
        """Rakamla başlayan bir sayıyı okur (float desteği dahil)."""
        lexeme = ""
        start_col = self.col
        
        
        while self._peek().isdigit():
            lexeme += self._advance()
            
        
        if self._peek() == '.' and self._peek_next().isdigit():
            lexeme += self._advance() 
            while self._peek().isdigit():
                lexeme += self._advance()
                
        self._add_token("CONSTANT", lexeme, self.line, start_col)

    def _process_string_literal(self):
        """ " ile başlayan bir string'i okur. """
        lexeme = ""
        start_col = self.col
        
        lexeme += self._advance() 
        
        while self._peek() != '"' and not self._is_at_end():
            if self._peek() == '\n':
              
                print(f"HATA: Satır {self.line} -> Kapanmamış string literal.")
                break 
            lexeme += self._advance()
            
        if self._is_at_end():
            print(f"HATA: Satır {self.line} -> Kapanmamış string literal (Dosya Sonu).")
        else:
            lexeme += self._advance() 
            
        self._add_token("STRING_LITERAL", lexeme, self.line, start_col)

    def _process_operator(self):
        """Operatörleri okur (çift karakterli ==, !=, >=, <= desteği dahil)."""
        start_col = self.col
        char1 = self._advance() 
        char2 = self._peek()   
        
       
        double_char_op = char1 + char2
        if double_char_op in ("==", "!=", ">=", "<=", "&&", "||"):
            self._advance() 
            self._add_token("OPERATOR", double_char_op, self.line, start_col)
        else:
          
            self._add_token("OPERATOR", char1, self.line, start_col)



if __name__ == "__main__":
    print("===== Lexical Analyzer Projesi Başlatıldı =====")
    
    
    keywords = load_keywords('keywords.csv')
    
    if not keywords:
        sys.exit("Program durduruldu.") 
    
    
    cleaned_code = preprocess_code('test_code.txt')
    
    if cleaned_code:
        print("\n--- TEMİZ KOD ÇIKTISI (Test amaçlı) ---")
        print(cleaned_code)
        print("--------------------------------------")
        
        
        print("\n===== TOKEN ANALİZİ BAŞLIYOR =====")
        
        lexer = LexicalAnalyzer(cleaned_code, keywords)
        tokens = lexer.tokenize()
        
        print(f"\nToplam {len(tokens)} adet token bulundu.")
        print("--------------------------------------")
        
      
        for token in tokens:
            print(token)
            
        print("===== ANALİZ TAMAMLANDI =====")