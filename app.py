from flask import Flask, render_template, request, jsonify
from logic import FileSystem

app = Flask(__name__)
fs = FileSystem()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/execute', methods=['POST'])
def execute():
    data = request.json
    raw_input = data.get('command', '').strip()
    
    if not raw_input:
        return jsonify({"output": "", "pwd": fs.pwd(), "files": get_files_data()})

    args = raw_input.split()
    cmd = args[0].lower()
    output = ""

    try:
        # 1. أمر ls (عرض الملفات)
        if cmd == "ls":
            output = fs.ls_l() if "-l" in args else "  ".join(fs.ls())
        
        # 2. أمر cd (التنقل)
        elif cmd == "cd":
            target = args[1] if len(args) > 1 else ".."
            success = fs.cd(target)
            output = f"Moved to {fs.pwd()}" if success else f"cd: {target}: No such directory"
        
        # 3. أمر mkdir (إنشاء فولدر)
        elif cmd == "mkdir":
            if len(args) > 1:
                fs.mkdir(args[1])
                output = f"Directory '{args[1]}' created."
            else: output = "mkdir: missing operand"
            
        # 4. أمر touch (إنشاء ملف)
        elif cmd == "touch":
            if len(args) > 1: output = fs.touch(args[1])
            else: output = "touch: missing file operand"
            
        # 5. أمر rm (حذف)
        elif cmd == "rm":
            if len(args) > 1:
                target = args[-1]
                flag = "-d" if "-d" in args else None
                success = fs.rm(target, flag=flag)
                output = f"Removed '{target}'" if success else f"rm: cannot remove '{target}': No such file or directory"
            else: output = "rm: missing operand"
            
        # 6. أمر cat (قراءة محتوى ملف)
        elif cmd == "cat":
            if len(args) > 1: output = fs.cat(args[1])
            else: output = "cat: missing operand"
            
        # 7. أمر chmod (تغيير الصلاحيات)
        elif cmd == "chmod":
            if len(args) > 2: output = fs.chmod(args[1], args[2])
            else: output = "chmod: missing operand"
            
        # 8. أمر pwd (المسار الحالي)
        elif cmd == "pwd":
            output = fs.pwd()
            
        # 9. أمر nano (تعديل سريع للملف - محاكاة)
        elif cmd == "nano":
            if len(args) > 2:
                filename = args[1]
                content = " ".join(args[2:])
                curr = fs.get_current_dir()
                curr[filename] = content
                fs.save_to_file()
                output = f"File '{filename}' updated with new content."
            else:
                output = "Usage: nano [filename] [content] (e.g., nano pp hello_world)"

        # 10. أمر clear
        elif cmd == "clear":
            output = "CLEAR_TERMINAL"
            
        else:
            output = f"Unknown command: {cmd}"
            
    except Exception as e:
        output = f"System Error: {str(e)}"

    return jsonify({
        "output": output,
        "pwd": fs.pwd(),
        "files": get_files_data()
    })

def get_files_data():
    curr_data = fs.get_current_dir()
    return [{"name": n, "is_dir": isinstance(curr_data[n], dict)} for n in fs.ls()]

if __name__ == '__main__':
    app.run(debug=True)