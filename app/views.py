from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import subprocess
import tempfile
import os
import ast
import re

def index(request):
    return render(request, 'index.html')

@csrf_exempt
def run_code(request):
    if request.method == 'POST':
        import json
        data = json.loads(request.body.decode('utf-8'))
        code = data.get('code', '')
        lang = data.get('lang', '')
        stdin = data.get('stdin', '')
        output = ''
        error = ''
        def sanitize_error(err, lang):
            import re
            # Replace Python file paths
            err = re.sub(r'File ".*?", line', 'File "<code>", line', err)
            if lang not in ['python']:
                # Replace file paths (for JS, java, c or C++ errors)
                err = re.sub(r'(at |\()?(?:[A-Za-z]:)?[^: )\n]*[\\/]', '<code>/', err)
                err = re.sub(r'<code>[^/]*', '<code>', err)
                # Remove file name and path in JS, java, c or C++ errors
                err = re.sub(r'.* <code>/[^\s:]+', '<code>', err)
                # Remove Node.js internal stack trace lines
                err = re.sub(r'^\s*at\s.*$', '', err, flags=re.MULTILINE)
                # Remove Node.js version info
                err = re.sub(r'^Node\.js v[\d.]+.*$', '', err, flags=re.MULTILINE)
            # Remove empty lines and deduplicate <code>
            err = re.sub(r'(\n\s*)+', '\n', err)
            err = re.sub(r'(<code>)+', '<code>', err)
            # Strip leading/trailing whitespace
            return err.strip()

        if lang == 'python':
            with tempfile.NamedTemporaryFile(delete=False, suffix='.py', mode='w', encoding='utf-8') as f:
                f.write(code)
                fname = f.name
            try:
                result = subprocess.run(['python', fname], capture_output=True, text=True, timeout=5, input=stdin)
                raw_output = result.stdout
                if 'input(' in code or 'input (' in code:
                    import re
                    input_lines = stdin.splitlines()
                    prompts = re.findall(r"input\((?:'([^']*)'|\"([^\"]*)\")?\)", code)
                    prompt_texts = [p[0] or p[1] or '' for p in prompts]
                    if not prompt_texts:
                        prompt_texts = [''] * code.count('input(')
                    
                    simulated_output = []
                    input_iter = iter(input_lines)
                    
                    for i, prompt in enumerate(prompt_texts):
                        simulated_output.append(prompt)
                        try:
                            user_input = next(input_iter)
                            simulated_output.append(user_input + '\n')
                        except StopIteration:
                            simulated_output.append('\n')
                    modified_code = code
                    input_values = stdin.splitlines()
                    
                    for i, value in enumerate(input_values):
                        if i < len(input_values):
                            modified_code = re.sub(r'input\([^)]*\)', f'"{value}"', modified_code, count=1)
                    
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.py', mode='w', encoding='utf-8') as temp_f:
                        temp_f.write(modified_code)
                        temp_fname = temp_f.name
                    
                    try:
                        temp_result = subprocess.run(['python', temp_fname], capture_output=True, text=True, timeout=5)
                        print_output = temp_result.stdout.strip()
                        if print_output:
                            simulated_output.append(print_output + '\n')
                    except:
                        pass
                    finally:
                        if os.path.exists(temp_fname):
                            os.remove(temp_fname)
                    
                    output = ''.join(simulated_output)
                else:
                    output = raw_output
                error = sanitize_error(result.stderr, lang)
            except Exception as e:
                error = str(e)
            finally:
                os.remove(fname)
        elif lang == 'cpp':
            with tempfile.NamedTemporaryFile(delete=False, suffix='.cpp', mode='w', encoding='utf-8') as f:
                f.write(code)
                fname = f.name
            exe_file = fname + '.exe'
            try:
                compile_result = subprocess.run(['g++', fname, '-o', exe_file], capture_output=True, text=True, timeout=10)
                if compile_result.returncode == 0:
                    run_result = subprocess.run([exe_file], capture_output=True, text=True, timeout=5, input=stdin)
                    output = run_result.stdout
                    error = sanitize_error(run_result.stderr, lang)
                else:
                    error = sanitize_error(compile_result.stderr, lang)
            except Exception as e:
                error = str(e)
            finally:
                if os.path.exists(fname):
                    os.remove(fname)
                if os.path.exists(exe_file):
                    os.remove(exe_file)
        elif lang == 'c':
            with tempfile.NamedTemporaryFile(delete=False, suffix='.c', mode='w', encoding='utf-8') as f:
                f.write(code)
                fname = f.name
            exe_file = fname + '.exe'
            try:
                compile_result = subprocess.run(['gcc', fname, '-o', exe_file], capture_output=True, text=True, timeout=10)
                if compile_result.returncode == 0:
                    run_result = subprocess.run([exe_file], capture_output=True, text=True, timeout=5, input=stdin)
                    output = run_result.stdout
                    error = sanitize_error(run_result.stderr, lang)
                else:
                    error = sanitize_error(compile_result.stderr, lang)
            except Exception as e:
                error = str(e)
            finally:
                if os.path.exists(fname):
                    os.remove(fname)
                if os.path.exists(exe_file):
                    os.remove(exe_file)
        elif lang == 'java':
            import re
            # First try to find a public class (which must match filename)
            public_class_match = re.search(r'public\s+class\s+([A-Za-z_][A-Za-z0-9_]*)', code)
            
            if public_class_match:
                # Use public class name
                class_name = public_class_match.group(1)
            else:
                # No public class, look for class with main method
                main_class_name = find_class_with_main_method(code)
                if main_class_name:
                    class_name = main_class_name
                else:
                    # Fallback to first class found
                    any_class_match = re.search(r'class\s+([A-Za-z_][A-Za-z0-9_]*)', code)
                    class_name = any_class_match.group(1) if any_class_match else None
            
            if class_name:
                temp_dir = tempfile.mkdtemp()
                fname = os.path.join(temp_dir, f'{class_name}.java')
                with open(fname, 'w', encoding='utf-8') as f:
                    f.write(code)
                class_file = os.path.join(temp_dir, f'{class_name}.class')
                try:
                    compile_result = subprocess.run(['javac', fname], capture_output=True, text=True, timeout=10)
                    if compile_result.returncode == 0:
                        run_result = subprocess.run(['java', '-cp', temp_dir, class_name], capture_output=True, text=True, timeout=5, input=stdin)
                        output = run_result.stdout
                        error = sanitize_error(run_result.stderr, lang)
                    else:
                        error = sanitize_error(compile_result.stderr, lang)
                except Exception as e:
                    error = str(e)
                finally:
                    if os.path.exists(fname):
                        os.remove(fname)
                    if os.path.exists(class_file):
                        os.remove(class_file)
                    if os.path.exists(temp_dir):
                        try:
                            os.rmdir(temp_dir)
                        except Exception:
                            pass
            else:
                with tempfile.NamedTemporaryFile(delete=False, suffix='.java', mode='w', encoding='utf-8') as f:
                    f.write(code)
                    fname = f.name
                class_file = fname.replace('.java', '.class')
                try:
                    compile_result = subprocess.run(['javac', fname], capture_output=True, text=True, timeout=10)
                    if compile_result.returncode == 0:
                        run_result = subprocess.run(['java', '-cp', os.path.dirname(fname), os.path.splitext(os.path.basename(fname))[0]], capture_output=True, text=True, timeout=5, input=stdin)
                        output = run_result.stdout
                        error = sanitize_error(run_result.stderr, lang)
                    else:
                        error = sanitize_error(compile_result.stderr, lang)
                except Exception as e:
                    error = str(e)
                finally:
                    if os.path.exists(fname):
                        os.remove(fname)
                    if os.path.exists(class_file):
                        os.remove(class_file)
        elif lang == 'javascript':
            with tempfile.NamedTemporaryFile(delete=False, suffix='.js', mode='w', encoding='utf-8') as f:
                f.write(code)
                fname = f.name
            try:
                result = subprocess.run(['node', fname], capture_output=True, text=True, timeout=5, input=stdin)
                output = result.stdout
                error = sanitize_error(result.stderr, lang)
            except Exception as e:
                error = str(e)
            finally:
                if os.path.exists(fname):
                    os.remove(fname)
        return JsonResponse({'output': output, 'error': error})
    return JsonResponse({'error': 'Invalid request'}, status=400)

@csrf_exempt
def check_syntax(request):
    if request.method == 'POST':
        import json
        data = json.loads(request.body.decode('utf-8'))
        code = data.get('code', '')
        lang = data.get('lang', '')
        errors = []
        
        try:
            if lang == 'python':
                errors = check_python_syntax(code)
            elif lang == 'javascript':
                errors = check_javascript_syntax(code)
            elif lang == 'java':
                errors = check_java_syntax(code)
            elif lang in ['cpp', 'c']:
                errors = check_c_cpp_syntax(code, lang)
        except Exception as e:
            # If syntax checking fails, return empty errors to avoid breaking the editor
            pass
        
        return JsonResponse({'errors': errors})
    return JsonResponse({'error': 'Invalid request'}, status=400)

def check_python_syntax(code):
    """Check Python syntax using ast module"""
    errors = []
    try:
        ast.parse(code)
    except SyntaxError as e:
        errors.append({
            'line': e.lineno,
            'column': e.offset or 1,
            'message': f"SyntaxError: {e.msg}",
            'length': 5
        })
    except Exception as e:
        errors.append({
            'line': 1,
            'column': 1,
            'message': f"Error: {str(e)}",
            'length': 5
        })
    return errors

def check_javascript_syntax(code):
    """Check JavaScript syntax using Node.js"""
    errors = []
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.js', mode='w', encoding='utf-8') as f:
            f.write(code)
            fname = f.name
        
        # Use node --check to validate syntax without execution
        result = subprocess.run(['node', '--check', fname], capture_output=True, text=True, timeout=3)
        
        if result.returncode != 0 and result.stderr:
            # Parse Node.js syntax error output
            error_text = result.stderr
            # Look for line numbers in the error
            line_match = re.search(r':(\d+)', error_text)
            if line_match:
                line_num = int(line_match.group(1))
                # Extract error message
                message_match = re.search(r'SyntaxError: (.+)', error_text)
                message = message_match.group(1) if message_match else "Syntax error"
                
                errors.append({
                    'line': line_num,
                    'column': 1,
                    'message': f"SyntaxError: {message}",
                    'length': 10
                })
    except Exception:
        pass
    finally:
        try:
            if 'fname' in locals() and os.path.exists(fname):
                os.remove(fname)
        except:
            pass
    
    return errors

def check_java_syntax(code):
    """Check Java syntax using javac"""
    errors = []
    try:
        # Extract class name - prioritize public class, then class with main method
        public_class_match = re.search(r'public\s+class\s+([A-Za-z_][A-Za-z0-9_]*)', code)
        
        if public_class_match:
            class_name = public_class_match.group(1)
        else:
            # No public class, look for class with main method
            main_class_name = find_class_with_main_method(code)
            if main_class_name:
                class_name = main_class_name
            else:
                # Fallback to first class found
                any_class_match = re.search(r'class\s+([A-Za-z_][A-Za-z0-9_]*)', code)
                class_name = any_class_match.group(1) if any_class_match else 'TempClass'
        
        temp_dir = tempfile.mkdtemp()
        fname = os.path.join(temp_dir, f'{class_name}.java')
        
        with open(fname, 'w', encoding='utf-8') as f:
            f.write(code)
        
        # Compile to check syntax
        result = subprocess.run(['javac', fname], capture_output=True, text=True, timeout=5)
        
        if result.returncode != 0 and result.stderr:
            # Parse javac error output
            error_lines = result.stderr.split('\n')
            for line in error_lines:
                if ':' in line and 'error:' in line:
                    # Extract line number and error message
                    parts = line.split(':')
                    if len(parts) >= 3:
                        try:
                            line_num = int(parts[1])
                            message = ':'.join(parts[3:]).strip()
                            errors.append({
                                'line': line_num,
                                'column': 1,
                                'message': f"Error: {message}",
                                'length': 10
                            })
                        except (ValueError, IndexError):
                            continue
    except Exception:
        pass
    finally:
        try:
            if 'fname' in locals() and os.path.exists(fname):
                os.remove(fname)
            if 'temp_dir' in locals() and os.path.exists(temp_dir):
                os.rmdir(temp_dir)
        except:
            pass
    
    return errors

def check_c_cpp_syntax(code, lang):
    """Check C/C++ syntax using gcc/g++"""
    errors = []
    try:
        suffix = '.cpp' if lang == 'cpp' else '.c'
        compiler = 'g++' if lang == 'cpp' else 'gcc'
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix, mode='w', encoding='utf-8') as f:
            f.write(code)
            fname = f.name
        
        # Compile with syntax check only
        result = subprocess.run([compiler, '-fsyntax-only', fname], capture_output=True, text=True, timeout=5)
        
        if result.returncode != 0 and result.stderr:
            # Parse gcc/g++ error output
            error_lines = result.stderr.split('\n')
            for line in error_lines:
                if ':' in line and ('error:' in line or 'warning:' in line):
                    parts = line.split(':')
                    if len(parts) >= 4:
                        try:
                            line_num = int(parts[1])
                            col_num = int(parts[2]) if parts[2].isdigit() else 1
                            message = ':'.join(parts[3:]).strip()
                            if 'error:' in message:
                                errors.append({
                                    'line': line_num,
                                    'column': col_num,
                                    'message': message,
                                    'length': 10
                                })
                        except (ValueError, IndexError):
                            continue
    except Exception:
        pass
    finally:
        try:
            if 'fname' in locals() and os.path.exists(fname):
                os.remove(fname)
        except:
            pass
    
    return errors

def find_class_with_main_method(code):
    """Find the class that contains the main method in Java code"""
    import re
    lines = code.split('\n')
    current_class = None
    brace_count = 0
    in_class = False
    
    for line in lines:
        stripped = line.strip()
        # Replace multiple spaces with a single space
        stripped = re.sub(r'\s{2,}', ' ', stripped)
        
        # Check for class declaration
        class_match = re.match(r'(?:public\s+)?class\s+([A-Za-z_][A-Za-z0-9_]*)', stripped)
        if class_match:
            current_class = class_match.group(1)
            in_class = True
            brace_count = 0
        
        # Count braces to track class scope
        if in_class:
            brace_count += stripped.count('{')
            brace_count -= stripped.count('}')
            
            # Check for main method within current class
            if 'public static void main' in stripped and 'String' in stripped:
                return current_class
            
            # If we've closed all braces, we're out of the class
            if brace_count <= 0 and '}' in stripped:
                in_class = False
                current_class = None
    
    return None
