from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import subprocess
import tempfile
import os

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
            main_class_match = re.search(r'class\s+([A-Za-z_][A-Za-z0-9_]*)', code)
            class_name = main_class_match.group(1) if main_class_match else None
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
