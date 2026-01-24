from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from app.models import Question, TestCase


class Command(BaseCommand):
    help = 'Add sample questions with test cases to the database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing questions before adding new ones',
        )

    def handle(self, *args, **options):
        # Get or create admin user
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={'is_staff': True, 'is_superuser': True}
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('Created admin user with password: admin123'))

        # Clear existing questions if requested
        if options['clear']:
            Question.objects.all().delete()
            self.stdout.write(self.style.WARNING('Cleared all existing questions'))

        # Sample questions data
        questions_data = [
            # EASY QUESTIONS
            {
                'title': 'Two Sum',
                'difficulty': 'easy',
                'description': '''Given an array of integers `nums` and an integer `target`, return the indices of the two numbers that add up to `target`.

You may assume that each input would have exactly one solution, and you may not use the same element twice.

**Example:**
```
Input: nums = [2, 7, 11, 15], target = 9
Output: [0, 1]
Explanation: nums[0] + nums[1] = 2 + 7 = 9
```

**Constraints:**
- 2 <= nums.length <= 10^4
- -10^9 <= nums[i] <= 10^9
- Only one valid answer exists.''',
                'starter_code_python': '''def two_sum(nums, target):
    # Your code here
    pass

# Read input
nums = list(map(int, input().split()))
target = int(input())
result = two_sum(nums, target)
print(result[0], result[1])''',
                'starter_code_javascript': '''const fs = require("fs");
const input = fs.readFileSync(0, "utf-8").trim().split("\\n");

function twoSum(nums, target) {
    // Your code here
}

const nums = input[0].split(" ").map(Number);
const target = parseInt(input[1]);
const result = twoSum(nums, target);
console.log(result[0], result[1]);''',
                'starter_code_java': '''import java.util.*;

public class Main {
    public static int[] twoSum(int[] nums, int target) {
        // Your code here
        return new int[]{0, 0};
    }
    
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String[] numsStr = sc.nextLine().split(" ");
        int[] nums = new int[numsStr.length];
        for (int i = 0; i < numsStr.length; i++) {
            nums[i] = Integer.parseInt(numsStr[i]);
        }
        int target = sc.nextInt();
        int[] result = twoSum(nums, target);
        System.out.println(result[0] + " " + result[1]);
    }
}''',
                'starter_code_cpp': '''#include <iostream>
#include <vector>
#include <sstream>
using namespace std;

vector<int> twoSum(vector<int>& nums, int target) {
    // Your code here
    return {0, 0};
}

int main() {
    string line;
    getline(cin, line);
    stringstream ss(line);
    vector<int> nums;
    int n;
    while (ss >> n) nums.push_back(n);
    
    int target;
    cin >> target;
    
    vector<int> result = twoSum(nums, target);
    cout << result[0] << " " << result[1] << endl;
    return 0;
}''',
                'starter_code_c': '''#include <stdio.h>
#include <stdlib.h>

void twoSum(int* nums, int numsSize, int target, int* result) {
    // Your code here
    result[0] = 0;
    result[1] = 0;
}

int main() {
    int nums[10000], numsSize = 0, target;
    char c;
    while (scanf("%d%c", &nums[numsSize], &c) == 2) {
        numsSize++;
        if (c == '\\n') break;
    }
    scanf("%d", &target);
    
    int result[2];
    twoSum(nums, numsSize, target, result);
    printf("%d %d\\n", result[0], result[1]);
    return 0;
}''',
                'test_cases': [
                    {'input': '2 7 11 15\n9', 'output': '0 1', 'explanation': 'nums[0] + nums[1] = 2 + 7 = 9', 'is_example': True},
                    {'input': '3 2 4\n6', 'output': '1 2', 'explanation': 'nums[1] + nums[2] = 2 + 4 = 6', 'is_example': True},
                    {'input': '3 3\n6', 'output': '0 1', 'explanation': 'nums[0] + nums[1] = 3 + 3 = 6', 'is_example': False},
                    {'input': '1 5 3 7 2\n8', 'output': '0 3', 'explanation': 'nums[0] + nums[3] = 1 + 7 = 8', 'is_example': False},
                    {'input': '-1 -2 -3 -4 -5\n-8', 'output': '2 4', 'explanation': 'nums[2] + nums[4] = -3 + -5 = -8', 'is_example': False},
                ]
            },
            {
                'title': 'Reverse String',
                'difficulty': 'easy',
                'description': '''Write a function that reverses a string.

**Example:**
```
Input: "hello"
Output: "olleh"
```

**Constraints:**
- 1 <= s.length <= 10^5
- s consists of printable ASCII characters.''',
                'starter_code_python': '''def reverse_string(s):
    # Your code here
    pass

s = input()
print(reverse_string(s))''',
                'starter_code_javascript': '''const fs = require("fs");
const input = fs.readFileSync(0, "utf-8").trim();

function reverseString(s) {
    // Your code here
}

console.log(reverseString(input));''',
                'starter_code_java': '''import java.util.*;

public class Main {
    public static String reverseString(String s) {
        // Your code here
        return "";
    }
    
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String s = sc.nextLine();
        System.out.println(reverseString(s));
    }
}''',
                'starter_code_cpp': '''#include <iostream>
#include <string>
using namespace std;

string reverseString(string s) {
    // Your code here
    return "";
}

int main() {
    string s;
    getline(cin, s);
    cout << reverseString(s) << endl;
    return 0;
}''',
                'starter_code_c': '''#include <stdio.h>
#include <string.h>

void reverseString(char* s) {
    // Your code here
}

int main() {
    char s[100001];
    fgets(s, sizeof(s), stdin);
    s[strcspn(s, "\\n")] = 0;
    reverseString(s);
    printf("%s\\n", s);
    return 0;
}''',
                'test_cases': [
                    {'input': 'hello', 'output': 'olleh', 'explanation': 'Reverse of "hello" is "olleh"', 'is_example': True},
                    {'input': 'world', 'output': 'dlrow', 'explanation': 'Reverse of "world" is "dlrow"', 'is_example': True},
                    {'input': 'a', 'output': 'a', 'explanation': 'Single character remains same', 'is_example': False},
                    {'input': 'ab', 'output': 'ba', 'explanation': 'Two characters swapped', 'is_example': False},
                    {'input': 'racecar', 'output': 'racecar', 'explanation': 'Palindrome remains same', 'is_example': False},
                ]
            },
            {
                'title': 'FizzBuzz',
                'difficulty': 'easy',
                'description': '''Given an integer `n`, return a list of strings where:
- "FizzBuzz" if the number is divisible by both 3 and 5
- "Fizz" if the number is divisible by 3
- "Buzz" if the number is divisible by 5
- The number itself as a string otherwise

Print each result on a new line.

**Example:**
```
Input: 5
Output:
1
2
Fizz
4
Buzz
```

**Constraints:**
- 1 <= n <= 10^4''',
                'starter_code_python': '''def fizzbuzz(n):
    # Your code here
    pass

n = int(input())
fizzbuzz(n)''',
                'starter_code_javascript': '''const fs = require("fs");
const n = parseInt(fs.readFileSync(0, "utf-8").trim());

function fizzBuzz(n) {
    // Your code here
}

fizzBuzz(n);''',
                'starter_code_java': '''import java.util.*;

public class Main {
    public static void fizzBuzz(int n) {
        // Your code here
    }
    
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        fizzBuzz(n);
    }
}''',
                'starter_code_cpp': '''#include <iostream>
using namespace std;

void fizzBuzz(int n) {
    // Your code here
}

int main() {
    int n;
    cin >> n;
    fizzBuzz(n);
    return 0;
}''',
                'starter_code_c': '''#include <stdio.h>

void fizzBuzz(int n) {
    // Your code here
}

int main() {
    int n;
    scanf("%d", &n);
    fizzBuzz(n);
    return 0;
}''',
                'test_cases': [
                    {'input': '5', 'output': '1\n2\nFizz\n4\nBuzz', 'explanation': '3 is divisible by 3, 5 is divisible by 5', 'is_example': True},
                    {'input': '15', 'output': '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz', 'explanation': '15 is divisible by both 3 and 5', 'is_example': True},
                    {'input': '3', 'output': '1\n2\nFizz', 'explanation': 'Only 3 is divisible by 3', 'is_example': False},
                    {'input': '1', 'output': '1', 'explanation': 'Just the number 1', 'is_example': False},
                ]
            },
            # MEDIUM QUESTIONS
            {
                'title': 'Valid Parentheses',
                'difficulty': 'medium',
                'description': '''Given a string `s` containing just the characters `'('`, `')'`, `'{'`, `'}'`, `'['` and `']'`, determine if the input string is valid.

An input string is valid if:
1. Open brackets must be closed by the same type of brackets.
2. Open brackets must be closed in the correct order.
3. Every close bracket has a corresponding open bracket of the same type.

Print "true" if valid, "false" otherwise.

**Example:**
```
Input: ()[]{}
Output: true
```

**Constraints:**
- 1 <= s.length <= 10^4
- s consists of parentheses only.''',
                'starter_code_python': '''def is_valid(s):
    # Your code here
    pass

s = input()
print("true" if is_valid(s) else "false")''',
                'starter_code_javascript': '''const fs = require("fs");
const s = fs.readFileSync(0, "utf-8").trim();

function isValid(s) {
    // Your code here
}

console.log(isValid(s) ? "true" : "false");''',
                'starter_code_java': '''import java.util.*;

public class Main {
    public static boolean isValid(String s) {
        // Your code here
        return false;
    }
    
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String s = sc.nextLine();
        System.out.println(isValid(s) ? "true" : "false");
    }
}''',
                'starter_code_cpp': '''#include <iostream>
#include <string>
#include <stack>
using namespace std;

bool isValid(string s) {
    // Your code here
    return false;
}

int main() {
    string s;
    cin >> s;
    cout << (isValid(s) ? "true" : "false") << endl;
    return 0;
}''',
                'starter_code_c': '''#include <stdio.h>
#include <string.h>
#include <stdbool.h>

bool isValid(char* s) {
    // Your code here
    return false;
}

int main() {
    char s[10001];
    scanf("%s", s);
    printf("%s\\n", isValid(s) ? "true" : "false");
    return 0;
}''',
                'test_cases': [
                    {'input': '()', 'output': 'true', 'explanation': 'Simple valid parentheses', 'is_example': True},
                    {'input': '()[]{}', 'output': 'true', 'explanation': 'All types of brackets properly closed', 'is_example': True},
                    {'input': '(]', 'output': 'false', 'explanation': 'Mismatched brackets', 'is_example': True},
                    {'input': '([)]', 'output': 'false', 'explanation': 'Wrong closing order', 'is_example': False},
                    {'input': '{[]}', 'output': 'true', 'explanation': 'Nested brackets properly closed', 'is_example': False},
                    {'input': '(((()', 'output': 'false', 'explanation': 'Unclosed brackets', 'is_example': False},
                ]
            },
            {
                'title': 'Palindrome Number',
                'difficulty': 'medium',
                'description': '''Given an integer `x`, return `true` if `x` is a palindrome, and `false` otherwise.

An integer is a palindrome when it reads the same backward as forward.

**Example:**
```
Input: 121
Output: true
Explanation: 121 reads as 121 from left to right and from right to left.
```

**Constraints:**
- -2^31 <= x <= 2^31 - 1

**Follow up:** Could you solve it without converting the integer to a string?''',
                'starter_code_python': '''def is_palindrome(x):
    # Your code here
    pass

x = int(input())
print("true" if is_palindrome(x) else "false")''',
                'starter_code_javascript': '''const fs = require("fs");
const x = parseInt(fs.readFileSync(0, "utf-8").trim());

function isPalindrome(x) {
    // Your code here
}

console.log(isPalindrome(x) ? "true" : "false");''',
                'starter_code_java': '''import java.util.*;

public class Main {
    public static boolean isPalindrome(int x) {
        // Your code here
        return false;
    }
    
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int x = sc.nextInt();
        System.out.println(isPalindrome(x) ? "true" : "false");
    }
}''',
                'starter_code_cpp': '''#include <iostream>
using namespace std;

bool isPalindrome(int x) {
    // Your code here
    return false;
}

int main() {
    int x;
    cin >> x;
    cout << (isPalindrome(x) ? "true" : "false") << endl;
    return 0;
}''',
                'starter_code_c': '''#include <stdio.h>
#include <stdbool.h>

bool isPalindrome(int x) {
    // Your code here
    return false;
}

int main() {
    int x;
    scanf("%d", &x);
    printf("%s\\n", isPalindrome(x) ? "true" : "false");
    return 0;
}''',
                'test_cases': [
                    {'input': '121', 'output': 'true', 'explanation': '121 reads the same forwards and backwards', 'is_example': True},
                    {'input': '-121', 'output': 'false', 'explanation': 'Negative numbers are not palindromes', 'is_example': True},
                    {'input': '10', 'output': 'false', 'explanation': '10 reads as 01 from right to left', 'is_example': True},
                    {'input': '12321', 'output': 'true', 'explanation': '12321 is a palindrome', 'is_example': False},
                    {'input': '0', 'output': 'true', 'explanation': 'Single digit is a palindrome', 'is_example': False},
                    {'input': '1000021', 'output': 'false', 'explanation': 'Not a palindrome', 'is_example': False},
                ]
            },
            {
                'title': 'Maximum Subarray',
                'difficulty': 'medium',
                'description': '''Given an integer array `nums`, find the subarray with the largest sum, and return its sum.

**Example:**
```
Input: -2 1 -3 4 -1 2 1 -5 4
Output: 6
Explanation: The subarray [4,-1,2,1] has the largest sum 6.
```

**Constraints:**
- 1 <= nums.length <= 10^5
- -10^4 <= nums[i] <= 10^4

**Follow up:** If you have figured out the O(n) solution, try coding another solution using the divide and conquer approach.''',
                'starter_code_python': '''def max_subarray(nums):
    # Your code here
    pass

nums = list(map(int, input().split()))
print(max_subarray(nums))''',
                'starter_code_javascript': '''const fs = require("fs");
const nums = fs.readFileSync(0, "utf-8").trim().split(" ").map(Number);

function maxSubArray(nums) {
    // Your code here
}

console.log(maxSubArray(nums));''',
                'starter_code_java': '''import java.util.*;

public class Main {
    public static int maxSubArray(int[] nums) {
        // Your code here
        return 0;
    }
    
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String[] parts = sc.nextLine().split(" ");
        int[] nums = new int[parts.length];
        for (int i = 0; i < parts.length; i++) {
            nums[i] = Integer.parseInt(parts[i]);
        }
        System.out.println(maxSubArray(nums));
    }
}''',
                'starter_code_cpp': '''#include <iostream>
#include <vector>
#include <sstream>
using namespace std;

int maxSubArray(vector<int>& nums) {
    // Your code here
    return 0;
}

int main() {
    string line;
    getline(cin, line);
    stringstream ss(line);
    vector<int> nums;
    int n;
    while (ss >> n) nums.push_back(n);
    cout << maxSubArray(nums) << endl;
    return 0;
}''',
                'starter_code_c': '''#include <stdio.h>

int maxSubArray(int* nums, int numsSize) {
    // Your code here
    return 0;
}

int main() {
    int nums[100000], numsSize = 0;
    while (scanf("%d", &nums[numsSize]) == 1) {
        numsSize++;
    }
    printf("%d\\n", maxSubArray(nums, numsSize));
    return 0;
}''',
                'test_cases': [
                    {'input': '-2 1 -3 4 -1 2 1 -5 4', 'output': '6', 'explanation': 'Subarray [4,-1,2,1] has sum 6', 'is_example': True},
                    {'input': '1', 'output': '1', 'explanation': 'Single element', 'is_example': True},
                    {'input': '5 4 -1 7 8', 'output': '23', 'explanation': 'Entire array has max sum', 'is_example': False},
                    {'input': '-1', 'output': '-1', 'explanation': 'Single negative element', 'is_example': False},
                    {'input': '-2 -1', 'output': '-1', 'explanation': 'Pick the larger negative', 'is_example': False},
                ]
            },
            # HARD QUESTIONS
            {
                'title': 'Longest Palindromic Substring',
                'difficulty': 'hard',
                'description': '''Given a string `s`, return the longest palindromic substring in `s`.

A palindrome is a string that reads the same backward as forward.

**Example:**
```
Input: babad
Output: bab
Explanation: "aba" is also a valid answer.
```

**Constraints:**
- 1 <= s.length <= 1000
- s consist of only digits and English letters.''',
                'starter_code_python': '''def longest_palindrome(s):
    # Your code here
    pass

s = input()
print(longest_palindrome(s))''',
                'starter_code_javascript': '''const fs = require("fs");
const s = fs.readFileSync(0, "utf-8").trim();

function longestPalindrome(s) {
    // Your code here
}

console.log(longestPalindrome(s));''',
                'starter_code_java': '''import java.util.*;

public class Main {
    public static String longestPalindrome(String s) {
        // Your code here
        return "";
    }
    
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String s = sc.nextLine();
        System.out.println(longestPalindrome(s));
    }
}''',
                'starter_code_cpp': '''#include <iostream>
#include <string>
using namespace std;

string longestPalindrome(string s) {
    // Your code here
    return "";
}

int main() {
    string s;
    cin >> s;
    cout << longestPalindrome(s) << endl;
    return 0;
}''',
                'starter_code_c': '''#include <stdio.h>
#include <string.h>

void longestPalindrome(char* s, char* result) {
    // Your code here
    result[0] = '\\0';
}

int main() {
    char s[1001], result[1001];
    scanf("%s", s);
    longestPalindrome(s, result);
    printf("%s\\n", result);
    return 0;
}''',
                'test_cases': [
                    {'input': 'babad', 'output': 'bab', 'explanation': '"bab" or "aba" are both valid', 'is_example': True},
                    {'input': 'cbbd', 'output': 'bb', 'explanation': 'The longest palindrome is "bb"', 'is_example': True},
                    {'input': 'a', 'output': 'a', 'explanation': 'Single character is a palindrome', 'is_example': False},
                    {'input': 'ac', 'output': 'a', 'explanation': 'No palindrome longer than 1', 'is_example': False},
                    {'input': 'racecar', 'output': 'racecar', 'explanation': 'Entire string is palindrome', 'is_example': False},
                ]
            },
            {
                'title': 'Merge K Sorted Arrays',
                'difficulty': 'hard',
                'description': '''Given `k` sorted arrays, merge them into one sorted array.

**Input Format:**
- First line: integer `k` (number of arrays)
- Next `k` lines: each line contains space-separated integers of a sorted array

**Output Format:**
- Single line with merged sorted array

**Example:**
```
Input:
3
1 4 5
1 3 4
2 6
Output: 1 1 2 3 4 4 5 6
```

**Constraints:**
- 1 <= k <= 10^4
- 0 <= array length <= 500
- -10^4 <= array[i] <= 10^4''',
                'starter_code_python': '''def merge_k_sorted(arrays):
    # Your code here
    pass

k = int(input())
arrays = []
for _ in range(k):
    line = input().strip()
    if line:
        arrays.append(list(map(int, line.split())))
    else:
        arrays.append([])
result = merge_k_sorted(arrays)
print(' '.join(map(str, result)))''',
                'starter_code_javascript': '''const fs = require("fs");
const lines = fs.readFileSync(0, "utf-8").trim().split("\\n");

function mergeKSorted(arrays) {
    // Your code here
}

const k = parseInt(lines[0]);
const arrays = [];
for (let i = 1; i <= k; i++) {
    if (lines[i] && lines[i].trim()) {
        arrays.push(lines[i].split(" ").map(Number));
    } else {
        arrays.push([]);
    }
}
console.log(mergeKSorted(arrays).join(" "));''',
                'starter_code_java': '''import java.util.*;

public class Main {
    public static int[] mergeKSorted(int[][] arrays) {
        // Your code here
        return new int[0];
    }
    
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int k = Integer.parseInt(sc.nextLine());
        int[][] arrays = new int[k][];
        for (int i = 0; i < k; i++) {
            String line = sc.nextLine().trim();
            if (line.isEmpty()) {
                arrays[i] = new int[0];
            } else {
                String[] parts = line.split(" ");
                arrays[i] = new int[parts.length];
                for (int j = 0; j < parts.length; j++) {
                    arrays[i][j] = Integer.parseInt(parts[j]);
                }
            }
        }
        int[] result = mergeKSorted(arrays);
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < result.length; i++) {
            if (i > 0) sb.append(" ");
            sb.append(result[i]);
        }
        System.out.println(sb.toString());
    }
}''',
                'starter_code_cpp': '''#include <iostream>
#include <vector>
#include <sstream>
using namespace std;

vector<int> mergeKSorted(vector<vector<int>>& arrays) {
    // Your code here
    return {};
}

int main() {
    int k;
    cin >> k;
    cin.ignore();
    vector<vector<int>> arrays(k);
    for (int i = 0; i < k; i++) {
        string line;
        getline(cin, line);
        stringstream ss(line);
        int n;
        while (ss >> n) arrays[i].push_back(n);
    }
    vector<int> result = mergeKSorted(arrays);
    for (int i = 0; i < result.size(); i++) {
        if (i > 0) cout << " ";
        cout << result[i];
    }
    cout << endl;
    return 0;
}''',
                'starter_code_c': '''#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int* mergeKSorted(int** arrays, int* sizes, int k, int* resultSize) {
    // Your code here
    *resultSize = 0;
    return NULL;
}

int main() {
    int k;
    scanf("%d", &k);
    getchar();
    
    int** arrays = malloc(k * sizeof(int*));
    int* sizes = malloc(k * sizeof(int));
    
    for (int i = 0; i < k; i++) {
        char line[10000];
        fgets(line, sizeof(line), stdin);
        arrays[i] = malloc(500 * sizeof(int));
        sizes[i] = 0;
        char* token = strtok(line, " \\n");
        while (token) {
            arrays[i][sizes[i]++] = atoi(token);
            token = strtok(NULL, " \\n");
        }
    }
    
    int resultSize;
    int* result = mergeKSorted(arrays, sizes, k, &resultSize);
    for (int i = 0; i < resultSize; i++) {
        if (i > 0) printf(" ");
        printf("%d", result[i]);
    }
    printf("\\n");
    return 0;
}''',
                'test_cases': [
                    {'input': '3\n1 4 5\n1 3 4\n2 6', 'output': '1 1 2 3 4 4 5 6', 'explanation': 'Merge three sorted arrays', 'is_example': True},
                    {'input': '2\n1 2 3\n4 5 6', 'output': '1 2 3 4 5 6', 'explanation': 'Non-overlapping arrays', 'is_example': True},
                    {'input': '1\n1', 'output': '1', 'explanation': 'Single array with one element', 'is_example': False},
                    {'input': '3\n\n\n1', 'output': '1', 'explanation': 'Arrays with empty arrays', 'is_example': False},
                    {'input': '2\n-5 -3 -1\n-4 -2 0', 'output': '-5 -4 -3 -2 -1 0', 'explanation': 'Negative numbers', 'is_example': False},
                ]
            },
            {
                'title': 'N-Queens',
                'difficulty': 'hard',
                'description': '''The n-queens puzzle is the problem of placing `n` queens on an `n x n` chessboard such that no two queens attack each other.

Given an integer `n`, return the number of distinct solutions to the n-queens puzzle.

**Example:**
```
Input: 4
Output: 2
Explanation: There are two distinct solutions to the 4-queens puzzle.
```

**Constraints:**
- 1 <= n <= 9''',
                'starter_code_python': '''def total_n_queens(n):
    # Your code here
    pass

n = int(input())
print(total_n_queens(n))''',
                'starter_code_javascript': '''const fs = require("fs");
const n = parseInt(fs.readFileSync(0, "utf-8").trim());

function totalNQueens(n) {
    // Your code here
}

console.log(totalNQueens(n));''',
                'starter_code_java': '''import java.util.*;

public class Main {
    public static int totalNQueens(int n) {
        // Your code here
        return 0;
    }
    
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        System.out.println(totalNQueens(n));
    }
}''',
                'starter_code_cpp': '''#include <iostream>
using namespace std;

int totalNQueens(int n) {
    // Your code here
    return 0;
}

int main() {
    int n;
    cin >> n;
    cout << totalNQueens(n) << endl;
    return 0;
}''',
                'starter_code_c': '''#include <stdio.h>

int totalNQueens(int n) {
    // Your code here
    return 0;
}

int main() {
    int n;
    scanf("%d", &n);
    printf("%d\\n", totalNQueens(n));
    return 0;
}''',
                'test_cases': [
                    {'input': '4', 'output': '2', 'explanation': 'Two solutions for 4-queens', 'is_example': True},
                    {'input': '1', 'output': '1', 'explanation': 'Only one way to place 1 queen', 'is_example': True},
                    {'input': '8', 'output': '92', 'explanation': '92 solutions for classic 8-queens', 'is_example': False},
                    {'input': '5', 'output': '10', 'explanation': '10 solutions for 5-queens', 'is_example': False},
                    {'input': '6', 'output': '4', 'explanation': '4 solutions for 6-queens', 'is_example': False},
                ]
            },
        ]

        # Create questions and test cases
        created_count = 0
        for q_data in questions_data:
            # Check if question already exists
            if Question.objects.filter(title=q_data['title']).exists():
                self.stdout.write(f"Question '{q_data['title']}' already exists, skipping...")
                continue

            question = Question.objects.create(
                title=q_data['title'],
                description=q_data['description'],
                difficulty=q_data['difficulty'],
                starter_code_python=q_data.get('starter_code_python', ''),
                starter_code_javascript=q_data.get('starter_code_javascript', ''),
                starter_code_java=q_data.get('starter_code_java', ''),
                starter_code_cpp=q_data.get('starter_code_cpp', ''),
                starter_code_c=q_data.get('starter_code_c', ''),
                created_by=admin_user
            )

            # Create test cases
            for tc_data in q_data['test_cases']:
                TestCase.objects.create(
                    question=question,
                    input_data=tc_data['input'],
                    expected_output=tc_data['output'],
                    explanation=tc_data.get('explanation', ''),
                    is_example=tc_data.get('is_example', False)
                )

            created_count += 1
            self.stdout.write(self.style.SUCCESS(f"Created: {q_data['title']} ({q_data['difficulty']})"))

        self.stdout.write(self.style.SUCCESS(f'\nSuccessfully added {created_count} questions with test cases!'))
