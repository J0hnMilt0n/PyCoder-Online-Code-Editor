from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Question, TestCase
import subprocess
import tempfile
import os
import ast
import re
import json
import glob
import shutil


def resolve_node_binary():
    """Find Node.js even when the web worker PATH omits the user's NVM directory."""
    node = shutil.which('node')
    if node:
        return node

    candidates = [
        os.path.expanduser('~/.nvm/alias/default/bin/node'),
        os.path.expanduser('~/.local/bin/node'),
        '/usr/local/bin/node',
        '/usr/bin/node',
        '/bin/node',
    ]
    candidates.extend(sorted(
        glob.glob(os.path.expanduser('~/.nvm/versions/node/*/bin/node')),
        reverse=True,
    ))
    for candidate in candidates:
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
    return None

def index(request):
    return render(request, 'index.html')

# Admin Authentication Views
def admin_login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None and user.is_staff:
            login(request, user)
            messages.success(request, 'Successfully logged in as admin!')
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Invalid credentials or not an admin user.')
    
    return render(request, 'admin_login.html')

def admin_logout_view(request):
    logout(request)
    messages.success(request, 'Successfully logged out.')
    return redirect('index')

@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied.')
        return redirect('index')
    
    questions = Question.objects.all()
    easy_count = questions.filter(difficulty='easy').count()
    medium_count = questions.filter(difficulty='medium').count()
    hard_count = questions.filter(difficulty='hard').count()
    
    return render(request, 'admin_dashboard.html', {
        'questions': questions,
        'easy_count': easy_count,
        'medium_count': medium_count,
        'hard_count': hard_count
    })

@login_required
def add_question(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied.')
        return redirect('index')
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        difficulty = request.POST.get('difficulty')
        language = request.POST.get('language')
        starter_code = request.POST.get('starter_code', '')
        
        # Get starter codes for all languages
        starter_code_python = request.POST.get('starter_code_python', '')
        starter_code_java = request.POST.get('starter_code_java', '')
        starter_code_javascript = request.POST.get('starter_code_javascript', '')
        starter_code_cpp = request.POST.get('starter_code_cpp', '')
        starter_code_c = request.POST.get('starter_code_c', '')
        
        # Create question
        question = Question.objects.create(
            title=title,
            description=description,
            difficulty=difficulty,
            language=language,
            starter_code=starter_code,
            starter_code_python=starter_code_python,
            starter_code_java=starter_code_java,
            starter_code_javascript=starter_code_javascript,
            starter_code_cpp=starter_code_cpp,
            starter_code_c=starter_code_c,
            created_by=request.user
        )
        
        # Add test cases
        test_inputs = request.POST.getlist('test_input[]')
        test_outputs = request.POST.getlist('test_output[]')
        test_explanations = request.POST.getlist('test_explanation[]')
        test_examples = request.POST.getlist('test_example[]')
        
        for i in range(len(test_inputs)):
            if test_inputs[i].strip() or test_outputs[i].strip():
                explanation = test_explanations[i] if i < len(test_explanations) else ''
                TestCase.objects.create(
                    question=question,
                    input_data=test_inputs[i],
                    expected_output=test_outputs[i],
                    explanation=explanation,
                    is_example=str(i) in test_examples
                )
        
        messages.success(request, f'Question "{title}" added successfully!')
        return redirect('admin_dashboard')
    
    return render(request, 'add_question.html')

@login_required
def edit_question(request, question_id):
    if not request.user.is_staff:
        messages.error(request, 'Access denied.')
        return redirect('index')
    
    question = get_object_or_404(Question, id=question_id)
    
    if request.method == 'POST':
        question.title = request.POST.get('title')
        question.description = request.POST.get('description')
        question.difficulty = request.POST.get('difficulty')
        question.language = request.POST.get('language')
        question.starter_code = request.POST.get('starter_code', '')
        question.starter_code_python = request.POST.get('starter_code_python', '')
        question.starter_code_java = request.POST.get('starter_code_java', '')
        question.starter_code_javascript = request.POST.get('starter_code_javascript', '')
        question.starter_code_cpp = request.POST.get('starter_code_cpp', '')
        question.starter_code_c = request.POST.get('starter_code_c', '')
        question.save()
        
        # Update test cases - delete existing and create new ones
        question.test_cases.all().delete()
        
        test_inputs = request.POST.getlist('test_input[]')
        test_outputs = request.POST.getlist('test_output[]')
        test_explanations = request.POST.getlist('test_explanation[]')
        test_examples = request.POST.getlist('test_example[]')
        
        for i in range(len(test_inputs)):
            if test_inputs[i].strip() or test_outputs[i].strip():
                explanation = test_explanations[i] if i < len(test_explanations) else ''
                TestCase.objects.create(
                    question=question,
                    input_data=test_inputs[i],
                    expected_output=test_outputs[i],
                    explanation=explanation,
                    is_example=str(i) in test_examples
                )
        
        messages.success(request, f'Question "{question.title}" updated successfully!')
        return redirect('admin_dashboard')
    
    return render(request, 'edit_question.html', {'question': question})

@login_required
def delete_question(request, question_id):
    if not request.user.is_staff:
        return JsonResponse({'error': 'Access denied'}, status=403)
    
    question = get_object_or_404(Question, id=question_id)
    title = question.title
    question.delete()
    messages.success(request, f'Question "{title}" deleted successfully!')
    return redirect('admin_dashboard')

# API Views
@csrf_exempt
def get_questions(request):
    """API endpoint to fetch all questions"""
    questions = Question.objects.all()
    questions_data = []
    
    for q in questions:
        # Get example test cases for display
        examples = []
        for tc in q.test_cases.filter(is_example=True):
            examples.append({
                'input': tc.input_data,
                'output': tc.expected_output,
                'explanation': tc.explanation or f'Expected output: {tc.expected_output}',
            })
        
        # Get ALL test cases for running tests
        test_cases = []
        for tc in q.test_cases.all():
            test_cases.append({
                'input': tc.input_data,
                'output': tc.expected_output,
                'explanation': tc.explanation or '',
                'is_example': tc.is_example
            })
        
        questions_data.append({
            'id': q.id,
            'title': q.title,
            'description': q.description,
            'difficulty': q.difficulty,
            'language': q.language,
            'starter_code': q.starter_code or '',
            'starter_code_python': q.starter_code_python or '',
            'starter_code_java': q.starter_code_java or '',
            'starter_code_javascript': q.starter_code_javascript or '',
            'starter_code_cpp': q.starter_code_cpp or '',
            'starter_code_c': q.starter_code_c or '',
            'examples': examples,
            'test_cases': test_cases
        })
    
    return JsonResponse({'questions': questions_data})

@csrf_exempt
def test_solution(request):
    """API endpoint to test user solution against test cases"""
    if request.method == 'POST':
        data = json.loads(request.body.decode('utf-8'))
        question_id = data.get('question_id')
        code = data.get('code', '')
        language = data.get('language', '')
        
        question = get_object_or_404(Question, id=question_id)
        test_cases = question.test_cases.all()
        
        results = []
        all_passed = True
        
        for tc in test_cases:
            result = run_code_with_input(code, language, tc.input_data)
            expected = tc.expected_output.strip()
            actual = result.get('output', '').strip()
            
            passed = expected == actual and not result.get('error')
            
            if not passed:
                all_passed = False
            
            results.append({
                'input': tc.input_data,
                'expected': expected,
                'actual': actual,
                'passed': passed,
                'error': result.get('error', ''),
                'is_example': tc.is_example
            })
        
        return JsonResponse({
            'all_passed': all_passed,
            'results': results,
            'total': len(results),
            'passed': sum(1 for r in results if r['passed'])
        })
    
    return JsonResponse({'error': 'Invalid request'}, status=400)

def run_code_with_input(code, lang, stdin):
    """Helper function to run code with given input"""
    output = ''
    error = ''
    
    def sanitize_error(err, lang, original_code=None):
        import re
        
        # For Python, try to fix line number discrepancies
        if lang == 'python' and original_code:
            original_lines = original_code.split('\n')
            
            dynamic_bootstrap_start = original_code.find("import builtins as __pycoder_builtins")
            dynamic_bootstrap_end = original_code.find("__pycoder_builtins.input = __pycoder_live_input")
            dynamic_bootstrap_lines = 0
            dynamic_bootstrap_last_line = 0
            if dynamic_bootstrap_start >= 0 and dynamic_bootstrap_end >= dynamic_bootstrap_start:
                dynamic_bootstrap_lines = original_code[dynamic_bootstrap_start:dynamic_bootstrap_end].count("\n") + 1
                dynamic_bootstrap_last_line = original_code[:dynamic_bootstrap_end].count("\n") + 1

            def fix_line_number(match):
                reported_line = int(match.group(1))

                # The browser prepends a seven-line input() bootstrap. Convert
                # traceback positions back to the learner's editor line numbers.
                # Lines before the injected block (comments/future imports) stay unchanged.
                if dynamic_bootstrap_lines and reported_line > dynamic_bootstrap_last_line:
                    return f'File "<code>", line {reported_line - dynamic_bootstrap_lines}'
                if dynamic_bootstrap_lines and reported_line > dynamic_bootstrap_last_line - dynamic_bootstrap_lines:
                    return f'File "<code>", line {reported_line}'
                
                # Special handling for empty lines at the beginning
                # Count leading empty lines and adjust accordingly
                leading_empty_lines = 0
                for line in original_lines:
                    if line.strip() == '':
                        leading_empty_lines += 1
                    else:
                        break
                
                # If reported line is 1 but there are leading empty lines, adjust
                if reported_line == 1 and leading_empty_lines > 0:
                    # Look for the first non-empty line that might contain the error
                    for i, line in enumerate(original_lines):
                        if line.strip() and not line.strip().startswith('#'):
                            return f'File "<code>", line {i + 1}'
                
                # For AttributeError, try to find the actual problematic line
                if 'AttributeError' in err:
                    # Extract the method name from the error message
                    method_match = re.search(r"'(\w+)' object has no attribute '(\w+)'", err)
                    if method_match:
                        object_type = method_match.group(1)
                        missing_method = method_match.group(2)
                        
                        # Look for lines calling the missing method
                        for i, line in enumerate(original_lines):
                            if f'.{missing_method}(' in line.strip():
                                return f'File "<code>", line {i + 1}'
                    
                    # Look for the exact error line from traceback
                    traceback_lines = err.split('\n')
                    for tb_line in traceback_lines:
                        tb_line = tb_line.strip()
                        if tb_line and not tb_line.startswith('File') and not tb_line.startswith('Traceback') and not tb_line.startswith('AttributeError') and '=' in tb_line:
                            # This might be the actual problematic line
                            for i, code_line in enumerate(original_lines):
                                if tb_line == code_line.strip():
                                    return f'File "<code>", line {i + 1}'
                    
                    # For other syntax errors, look for patterns mentioned in the error
                    error_lines = err.split('\n')
                    for error_line in error_lines:
                        if error_line.strip() and not error_line.startswith('File') and not error_line.startswith('SyntaxError'):
                            # This might be the problematic code line
                            clean_error_line = error_line.strip()
                            for i, code_line in enumerate(original_lines):
                                if clean_error_line in code_line.strip():
                                    return f'File "<code>", line {i + 1}'
                
                # For NameError, try to find the actual problematic line
                if 'NameError' in err:
                    # Extract the undefined variable name from the error message
                    name_match = re.search(r"name '(\w+)' is not defined", err)
                    if name_match:
                        undefined_var = name_match.group(1)
                        
                        # Look for lines using the undefined variable
                        for i, line in enumerate(original_lines):
                            line_stripped = line.strip()
                            # Check if this line contains the undefined variable
                            # Use word boundaries to avoid partial matches
                            if re.search(r'\b' + re.escape(undefined_var) + r'\b', line_stripped):
                                return f'File "<code>", line {i + 1}'
                    
                    # Fallback: look for any non-empty lines that might contain variables
                    for i, line in enumerate(original_lines):
                        line_stripped = line.strip()
                        if (line_stripped and 
                            not line_stripped.startswith('#') and 
                            not line_stripped.startswith('def ') and 
                            not line_stripped.startswith('class ') and
                            not '=' in line_stripped and
                            not line_stripped.startswith('import ') and
                            not line_stripped.startswith('from ')):
                            # This might be a line with just a variable reference
                            return f'File "<code>", line {i + 1}'
                
                # For other errors, try to find patterns in the traceback
                # Extract the actual code line from the traceback if available
                traceback_lines = err.split('\n')
                for j, tb_line in enumerate(traceback_lines):
                    tb_line_clean = tb_line.strip()
                    # Look for lines that contain actual code (not file paths, not error messages)
                    if (tb_line_clean and 
                        not tb_line_clean.startswith('File') and 
                        not tb_line_clean.startswith('Traceback') and 
                        not tb_line_clean.startswith('^') and
                        not tb_line_clean.startswith('~') and
                        not 'Error:' in tb_line_clean and
                        ('=' in tb_line_clean or '(' in tb_line_clean or len(tb_line_clean.split()) == 1)):
                        # This might be the actual code line from traceback
                        for i, code_line in enumerate(original_lines):
                            if tb_line_clean == code_line.strip():
                                return f'File "<code>", line {i + 1}'
                            # Also try partial matches for cases where traceback shows truncated code
                            elif len(tb_line_clean) > 2 and tb_line_clean in code_line.strip():
                                return f'File "<code>", line {i + 1}'
                            # For single word variables, check if the word appears in the line
                            elif (len(tb_line_clean.split()) == 1 and 
                                  len(tb_line_clean) > 1 and 
                                  tb_line_clean.isalpha() and
                                  re.search(r'\b' + re.escape(tb_line_clean) + r'\b', code_line.strip())):
                                return f'File "<code>", line {i + 1}'
                
                # For other errors, try common offsets
                # Test different offset values to find the most reasonable one  
                possible_offsets = [-3, -2, -1, 0, 1]  # Try wider range of offsets
                
                for offset in possible_offsets:
                    adjusted_line = reported_line + offset
                    if 1 <= adjusted_line <= len(original_lines):
                        return f'File "<code>", line {adjusted_line}'
                
                # Fallback: cap at the last line
                final_line = min(reported_line, len(original_lines))
                return f'File "<code>", line {final_line}'
            
            # Remove the synthetic traceback frame created by the browser's
            # injected exec(compile(...)) wrapper. Traceback frame lines are
            # indented by Python, so allow leading whitespace before "File".
            # Keep the following learner-code frame and its adjusted line number.
            err = re.sub(
                r'(?m)^\s*File "<code>", line \d+, in <module>\r?\n'
                r'\s*exec\(compile\(__pycoder_source,[^\r\n]*\)\s*\r?\n?',
                '',
                err
            )
            err = re.sub(r'File ".*?", line (\d+)', fix_line_number, err)
        
        # For Java, fix line number discrepancies
        elif lang == 'java' and original_code:
            original_lines = original_code.split('\n')
            
            def fix_java_line_number(match):
                reported_line = int(match.group(2))
                
                # Look for the error pattern mentioned in the error (like "} static hi(){")
                error_lines = err.split('\n')
                for error_line in error_lines:
                    if error_line.strip() and not error_line.startswith(match.group(1)) and '{' in error_line:
                        # This might be the problematic code line
                        clean_error_line = error_line.strip().replace('^', '').replace('~', '').strip()
                        for i, code_line in enumerate(original_lines):
                            if clean_error_line in code_line.strip() or code_line.strip() in clean_error_line:
                                return f'{match.group(1)}:{i + 1}:'
                
                # For Java compilation errors, try both positive and negative offsets as fallback
                possible_offsets = [+2, +1, 0, -1, -2, -3, -4, -5, -6]  # Try positive offsets first, then negative
                
                for offset in possible_offsets:
                    adjusted_line = reported_line + offset
                    if 1 <= adjusted_line <= len(original_lines):
                        return f'{match.group(1)}:{adjusted_line}:'
                
                # Fallback: cap at the last line
                final_line = min(reported_line, len(original_lines))
                return f'{match.group(1)}:{final_line}:'
            
            # Look for Java error patterns with line numbers
            err = re.sub(r'(\w+\.java):(\d+):', fix_java_line_number, err)
        else:
            # Replace Python file paths (fallback)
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
            # Ensure consistent line endings and no extra blank lines
            normalized_code = code.replace('\r\n', '\n').replace('\r', '\n')
            # Remove any trailing whitespace that might add extra lines
            normalized_code = '\n'.join(line.rstrip() for line in normalized_code.split('\n'))
            f.write(normalized_code)
            fname = f.name
        try:
            result = subprocess.run(['python', fname], capture_output=True, text=True, timeout=5, input=stdin)
            output = result.stdout
            # Dynamic-input wrappers compile the learner source under <code>; do not remap its traceback lines against the generated wrapper.\n            is_dynamic_input_wrapper = lang == 'python' and '__PYCODER_DYNAMIC_INPUT__' in code\n            error = sanitize_error(result.stderr, lang, None if is_dynamic_input_wrapper else code)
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
                    error = sanitize_error(run_result.stderr, lang, code)
                else:
                    error = sanitize_error(compile_result.stderr, lang, code)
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
                    error = sanitize_error(run_result.stderr, lang, code)
                else:
                    error = sanitize_error(compile_result.stderr, lang, code)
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
            node_binary = resolve_node_binary()
            if not node_binary:
                error = "Node.js is not visible to the PythonAnywhere web app. Add your Node.js bin directory to the web app PATH or install Node.js for this account."
            else:
                result = subprocess.run([node_binary, fname], capture_output=True, text=True, timeout=5, input=stdin)
                output = result.stdout
                error = sanitize_error(result.stderr, lang)
        except Exception as e:
            error = str(e)
        finally:
            if os.path.exists(fname):
                os.remove(fname)
    
    return {'output': output, 'error': error}

@csrf_exempt
def run_code(request):
    if request.method == 'POST':
        data = json.loads(request.body.decode('utf-8'))
        code = data.get('code', '')
        lang = data.get('lang', '')
        stdin = data.get('stdin', '')
        
        result = run_code_with_input(code, lang, stdin)
        return JsonResponse(result)
    return JsonResponse({'error': 'Invalid request'}, status=400)

@csrf_exempt
def check_syntax(request):
    if request.method == 'POST':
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
        node_binary = resolve_node_binary()
        if not node_binary:
            return errors
        result = subprocess.run([node_binary, '--check', fname], capture_output=True, text=True, timeout=3)
        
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
    # Look for: public static void main(String[] args) or similar variants
    # within a class definition
    classes = re.findall(r'class\s+([A-Za-z_][A-Za-z0-9_]*)', code)
    
    for class_name in classes:
        # Check if this class contains a main method
        # Create regex pattern to find main method in this class
        class_pattern = rf'class\s+{class_name}\s*{{([^}}]*?public\s+static\s+void\s+main\s*\(.*?\).*?}})'
        if re.search(class_pattern, code, re.DOTALL):
            return class_name
    
    return None

@csrf_exempt
def run_code(request):
    if request.method == 'POST':
        data = json.loads(request.body.decode('utf-8'))
        code = data.get('code', '')
        lang = data.get('lang', '')
        stdin = data.get('stdin', '')
        
        result = run_code_with_input(code, lang, stdin)
        return JsonResponse(result)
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
