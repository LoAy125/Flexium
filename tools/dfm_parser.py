import os
import struct
import io

class DFMParser:
    VA_NULL = 0
    VA_LIST = 1
    VA_INT8 = 2
    VA_INT16 = 3
    VA_INT32 = 4
    VA_EXTENDED = 5
    VA_STRING = 6
    VA_IDENT = 7
    VA_FALSE = 8
    VA_TRUE = 9
    VA_BINARY = 10
    VA_SET = 11
    VA_LSTRING = 12
    VA_NIL = 13
    VA_COLLECTION = 14
    VA_SINGLE = 15
    VA_CURRENCY = 16
    VA_DATE = 17
    VA_WSTRING = 18
    VA_INT64 = 19
    VA_UTF8STRING = 20

    def __init__(self, data):
        self.stream = io.BytesIO(data)

    def read_byte(self):
        b = self.stream.read(1)
        if not b:
            return None
        return b[0]

    def read_word(self):
        b = self.stream.read(2)
        if len(b) < 2: return 0
        return struct.unpack('<H', b)[0]

    def read_int16(self):
        b = self.stream.read(2)
        if len(b) < 2: return 0
        return struct.unpack('<h', b)[0]

    def read_int32(self):
        b = self.stream.read(4)
        if len(b) < 4: return 0
        return struct.unpack('<i', b)[0]

    def read_int64(self):
        b = self.stream.read(8)
        if len(b) < 8: return 0
        return struct.unpack('<q', b)[0]

    def read_str(self):
        length = self.read_byte()
        if length is None: return ""
        b = self.stream.read(length)
        return b.decode('latin1', errors='replace')

    def read_lstr(self):
        length = self.read_int32()
        if length <= 0 or length > 10000000: return ""
        b = self.stream.read(length)
        return b.decode('latin1', errors='replace')

    def read_wstr(self):
        length = self.read_int32()
        if length <= 0 or length > 10000000: return ""
        b = self.stream.read(length * 2)
        return b.decode('utf-16le', errors='replace')

    def read_utf8(self):
        length = self.read_int32()
        if length <= 0 or length > 10000000: return ""
        b = self.stream.read(length)
        return b.decode('utf-8', errors='replace')

    def read_value(self):
        vtype = self.read_byte()
        if vtype is None:
            return None
        if vtype == self.VA_NULL:
            return None
        elif vtype == self.VA_LIST:
            items = []
            while True:
                val = self.read_value()
                if val is None: # VA_NULL indicates end of list
                    break
                items.append(val)
            return items
        elif vtype == self.VA_INT8:
            b = self.stream.read(1)
            return struct.unpack('<b', b)[0] if b else 0
        elif vtype == self.VA_INT16:
            return self.read_int16()
        elif vtype == self.VA_INT32:
            return self.read_int32()
        elif vtype == self.VA_EXTENDED:
            # 10 bytes extended float
            b = self.stream.read(10)
            return "<ExtendedFloat>"
        elif vtype == self.VA_STRING:
            return self.read_str()
        elif vtype == self.VA_IDENT:
            return self.read_str()
        elif vtype == self.VA_FALSE:
            return False
        elif vtype == self.VA_TRUE:
            return True
        elif vtype == self.VA_BINARY:
            count = self.read_int32()
            if count > 0:
                self.stream.read(count) # skip binary
            return f"<BinaryData: {count} bytes>"
        elif vtype == self.VA_SET:
            items = []
            while True:
                s = self.read_str()
                if not s:
                    break
                items.append(s)
            return f"[{', '.join(items)}]"
        elif vtype == self.VA_LSTRING:
            return self.read_lstr()
        elif vtype == self.VA_NIL:
            return "nil"
        elif vtype == self.VA_COLLECTION:
            # collection of items
            items = []
            while True:
                b = self.read_byte()
                if b == 0:
                    break
                # Each item in collection
                # Read properties inside item
                item_props = {}
                while True:
                    prop_name = self.read_str()
                    if not prop_name:
                        break
                    prop_val = self.read_value()
                    item_props[prop_name] = prop_val
                items.append(item_props)
            return items
        elif vtype == self.VA_SINGLE:
            b = self.stream.read(4)
            return struct.unpack('<f', b)[0] if len(b) == 4 else 0.0
        elif vtype == self.VA_CURRENCY:
            b = self.stream.read(8)
            return struct.unpack('<q', b)[0] / 10000.0 if len(b) == 8 else 0.0
        elif vtype == self.VA_DATE:
            b = self.stream.read(8)
            return "<Date>"
        elif vtype == self.VA_WSTRING:
            return self.read_wstr()
        elif vtype == self.VA_INT64:
            return self.read_int64()
        elif vtype == self.VA_UTF8STRING:
            return self.read_utf8()
        else:
            return f"<UnknownType: {vtype}>"

    def parse_object(self, indent=0):
        ind = "  " * indent
        flags = self.read_byte()
        if flags is None:
            return ""
        
        # In DFM, flags byte contains flags such as isInherited, isChild, etc.
        # then type name, then object name
        type_name = self.read_str()
        obj_name = self.read_str()
        
        lines = []
        is_inline = bool(flags & 1)
        is_inherited = bool(flags & 2)
        obj_prefix = "inherited" if is_inherited else ("inline" if is_inline else "object")
        
        if obj_name:
            lines.append(f"{ind}{obj_prefix} {obj_name}: {type_name}")
        else:
            lines.append(f"{ind}{obj_prefix} {type_name}")
            
        # Parse properties
        while True:
            prop_name = self.read_str()
            if not prop_name:
                break
            val = self.read_value()
            if isinstance(val, str) and "\n" in val:
                lines.append(f"{ind}  {prop_name} = '{val}'")
            elif isinstance(val, list):
                lines.append(f"{ind}  {prop_name} = (")
                for it in val:
                    lines.append(f"{ind}    {repr(it)}")
                lines.append(f"{ind}  )")
            elif isinstance(val, dict):
                lines.append(f"{ind}  {prop_name} = {val}")
            else:
                lines.append(f"{ind}  {prop_name} = {repr(val)}")

        # Parse child objects
        while True:
            # Check if there is next child object or end of object
            cur_pos = self.stream.tell()
            b = self.read_byte()
            if b is None or b == 0:
                break
            # Rewind 1 byte and parse child object
            self.stream.seek(cur_pos)
            child_text = self.parse_object(indent + 1)
            if child_text:
                lines.append(child_text)
            else:
                break
                
        lines.append(f"{ind}end")
        return "\n".join(lines)

    def parse(self):
        magic = self.stream.read(4)
        if magic != b"TPF0":
            return None
        return self.parse_object(0)

print("DFM Parser initialized.")
