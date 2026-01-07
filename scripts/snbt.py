import re

class TypedValue:
    def __init__(self, value, suffix=''):
        self.value = value
        self.suffix = suffix

    def __repr__(self):
        return f"{self.value}{self.suffix}"

class SNBTParser:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.length = len(text)

    def parse(self):
        self.skip_whitespace()
        if self.pos >= self.length:
            return None
        return self.parse_value()

    def skip_whitespace(self):
        while self.pos < self.length and self.text[self.pos].isspace():
            self.pos += 1

    def peek(self):
        if self.pos < self.length:
            return self.text[self.pos]
        return None

    def parse_value(self):
        char = self.peek()
        if char == '{':
            return self.parse_compound()
        elif char == '[':
            return self.parse_list_or_array()
        elif char in ('"', "'"):
            return self.parse_string()
        elif char.isdigit() or char == '-' or char == '+':
            return self.parse_number()
        else:
            return self.parse_unquoted_string()

    def parse_compound(self):
        self.pos += 1 # Skip '{'
        res = {}
        self.skip_whitespace()
        while self.peek() and self.peek() != '}':
            key = self.parse_string_key()
            self.skip_whitespace()
            if self.peek() != ':':
                raise ValueError(f"Expected ':' after key at {self.pos}")
            self.pos += 1 # Skip ':'
            self.skip_whitespace()
            val = self.parse_value()
            res[key] = val
            self.skip_whitespace()
            if self.peek() == ',':
                self.pos += 1
                self.skip_whitespace()
        if self.peek() == '}':
            self.pos += 1 # Skip '}'
        return res

    def parse_list_or_array(self):
        self.pos += 1 # Skip '['
        res = []
        self.skip_whitespace()
        # Handle array types like [B; 1, 2, 3]
        if self.peek() and self.text[self.pos:self.pos+2] in ('B;', 'I;', 'L;'):
            # For now simplified: skipping the type prefix and treating like list
            self.pos += 2
            self.skip_whitespace()

        while self.peek() and self.peek() != ']':
            val = self.parse_value()
            res.append(val)
            self.skip_whitespace()
            if self.peek() == ',':
                self.pos += 1
                self.skip_whitespace()
        if self.peek() == ']':
            self.pos += 1 # Skip ']'
        return res

    def parse_string(self):
        quote = self.text[self.pos]
        self.pos += 1
        start = self.pos
        while self.pos < self.length:
            char = self.text[self.pos]
            if char == '\\':
                self.pos += 2
                continue
            if char == quote:
                val = self.text[start:self.pos].replace('\\' + quote, quote)
                self.pos += 1
                return val
            self.pos += 1
        raise ValueError("Unterminated string")

    def parse_string_key(self):
        char = self.peek()
        if char in ('"', "'"):
            return self.parse_string()
        return self.parse_unquoted_string()

    def parse_unquoted_string(self):
        start = self.pos
        while self.pos < self.length:
            char = self.text[self.pos]
            if char.isalnum() or char in '_-.+':
                self.pos += 1
            else:
                break
        return self.text[start:self.pos]

    def parse_number(self):
        start = self.pos
        if self.text[self.pos] in '-+':
            self.pos += 1
        while self.pos < self.length:
            char = self.text[self.pos]
            if char.isdigit() or char == '.':
                self.pos += 1
            elif char.lower() in 'bslfd':
                self.pos += 1
                break
            else:
                break
        
        raw = self.text[start:self.pos]
        try:
            val_str = raw
            suffix = ''
            if raw[-1].lower() in 'bslfd':
                suffix = raw[-1].lower()
                val_str = raw[:-1]
            
            if '.' in val_str or suffix in ('f', 'd'):
                return TypedValue(float(val_str), suffix) if suffix else float(val_str)
            return TypedValue(int(val_str), suffix) if suffix else int(val_str)
        except:
             return raw

def parse_snbt(text):
    return SNBTParser(text).parse()

def dump_snbt(data, indent=0, level=0):
    space = "  " * level if indent else ""
    next_space = "  " * (level + 1) if indent else ""
    newline = "\n" if indent else ""

    if isinstance(data, dict):
        items = []
        for k, v in data.items():
            quoted_key = k if re.match(r'^[a-zA-Z0-9_.-]+$', k) else f'"{k}"'
            items.append(f"{next_space}{quoted_key}: {dump_snbt(v, indent, level + 1)}")
        body = (f",{newline}").join(items)
        return f"{{{newline}{body}{newline}{space}}}"
    elif isinstance(data, list):
        items = [dump_snbt(x, indent, level + 1) for x in data]
        if indent:
             body = (f",{newline}{next_space}").join(items)
             return f"[{newline}{next_space}{body}{newline}{space}]"
        else:
             return f"[{', '.join(items)}]"
    elif isinstance(data, TypedValue):
        return str(data)
    elif isinstance(data, str):
        return f'"{data}"'
    elif isinstance(data, bool):
        return "1b" if data else "0b"
    elif isinstance(data, float):
        # Default float usually needs 'f' or 'd' if we want precision but let's see
        return str(data)
    else:
        return str(data)
