import json
import os
from datetime import datetime
import random

class FileSystem:
    def __init__(self):
        self.root = {"home": {}}
        self.current_path = ["home"]
        self.metadata = {} 
        self.load_from_file()

    def get_current_dir(self):
        temp = self.root
        for folder in self.current_path:
            temp = temp[folder]
        return temp

    def get_time(self):
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def update_metadata(self, name, atime=None, mtime=None, ctime=None, content_len=0, permissions=None, is_dir=False):
        path = "/".join(self.current_path) + "/" + name
        now = self.get_time()
        
        if path not in self.metadata:
            default_perm = "drwxr-xr-x" if is_dir else "-rw-r--r--"
            size = content_len if content_len > 0 else random.randint(1, 4)
            self.metadata[path] = {"atime": now, "mtime": now, "ctime": now, "size": size, "perm": default_perm}
        
        if atime: self.metadata[path]["atime"] = atime
        if mtime: self.metadata[path]["mtime"] = mtime
        if ctime: self.metadata[path]["ctime"] = ctime
        if content_len >= 0: self.metadata[path]["size"] = content_len
        if permissions: self.metadata[path]["perm"] = permissions
        self.metadata[path]["ctime"] = now

    def mkdir(self, folder_name):
        curr = self.get_current_dir()
        if folder_name not in curr:
            curr[folder_name] = {}
            self.update_metadata(folder_name, is_dir=True)
            self.save_to_file()
            return True
        return False

    def chmod(self, mode, name):
        path = "/".join(self.current_path) + "/" + name
        if path in self.metadata:
            mapping = {"7": "rwx", "6": "rw-", "5": "r-x", "4": "r--", "0": "---"}
            if len(mode) == 3 and all(c in mapping for c in mode):
                new_p = ("d" if isinstance(self.get_current_dir()[name], dict) else "-")
                new_p += "".join(mapping[c] for c in mode)
                self.update_metadata(name, permissions=new_p)
                self.save_to_file()
                return f"Permissions of '{name}' changed to {new_p}"
            return "chmod: invalid mode"
        return "chmod: file not found"

    def ls_l(self):
        curr = self.get_current_dir()
        result = []
        for name in curr.keys():
            path = "/".join(self.current_path) + "/" + name
            meta = self.metadata.get(path, {})
            perm = meta.get("perm", "-rw-r--r--") # Default if missing
            size = meta.get("size", 0)
            mtime = meta.get("mtime", "---")
            result.append(f"{perm}  1 user group  {size}  {mtime}  {name}")
        return "\n".join(result) if result else "Directory is empty"

    def cat(self, name):
        curr = self.get_current_dir()
        if name in curr:
            path = "/".join(self.current_path) + "/" + name
            meta = self.metadata.get(path, {})
            # شرط الأمان: لو مفيش مفتاح perm اعتبره مسموح للقراءة مؤقتاً
            perm = meta.get("perm", "r") 
            if "r" not in perm: return "cat: Permission denied"
            return curr[name] if isinstance(curr[name], str) else "cat: error: is a directory"
        return "cat: no such file"

    def rm(self, name, flag=None):
        curr = self.get_current_dir()
        if name in curr:
            is_dir = isinstance(curr[name], dict)
            if flag == "-d" and is_dir and len(curr[name]) > 0:
                return "rm: Directory not empty"
            del curr[name]
            path = "/".join(self.current_path) + "/" + name
            if path in self.metadata: del self.metadata[path]
            self.save_to_file()
            return True
        return False

    def nano(self, name, content):
        path = "/".join(self.current_path) + "/" + name
        if path in self.metadata and "w" not in self.metadata.get("perm", "w"):
            return "nano: Permission denied"
        curr = self.get_current_dir()
        curr[name] = content
        self.update_metadata(name, mtime=self.get_time(), content_len=len(content))
        self.save_to_file()
        return f"File '{name}' saved."

    def touch(self, name):
        curr = self.get_current_dir()
        if name not in curr:
            curr[name] = "" 
            self.update_metadata(name)
        else:
            self.update_metadata(name, atime=self.get_time())
        self.save_to_file()
        return f"Touch: {name}"

    def ls(self): return list(self.get_current_dir().keys())
    def pwd(self): return "/" + "/".join(self.current_path)
    def cd(self, path):
        if not path or path == "~": self.current_path = ["home"]; return True
        if path == "..":
            if len(self.current_path) > 1: self.current_path.pop(); return True
            return False
        curr = self.get_current_dir()
        if path in curr and isinstance(curr[path], dict):
            self.current_path.append(path); return True
        return False

    def save_to_file(self):
        with open("system_data.json", "w") as f:
            json.dump({"root": self.root, "metadata": self.metadata}, f)

    def load_from_file(self):
        if os.path.exists("system_data.json"):
            try:
                with open("system_data.json", "r") as f:
                    data = json.load(f); self.root = data["root"]; self.metadata = data["metadata"]
            except: self.root = {"home": {}}
    # لازم تبدأ من نفس مستوى def اللي فوقيها بالظبط
    def run_file(self, filename):
        name = filename.replace("./", "")
        
        if name in self.metadata:
            perms = self.metadata[name].get('permissions', '')
            if 'x' in perms:
                # التأكد إن الدالة دي موجودة عندك في الكلاس
                return self.get_file_content(name) 
            else:
                return f"Permission denied: {name} is not executable."
        return f"File not found: {name}"        