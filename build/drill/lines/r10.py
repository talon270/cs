"""
LINES · C DRILL · ROUND 10 (strings)
One plain-English reading for every code line the round 10 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: a string is a char array
    r'char city[15] = "Calcutta";':
        r"Make an array of 15 `char` and fill it with the text. The 8 letters take slots 0 to 7. C puts a `\0` byte in slot 8 to mark the end. The remaining slots are filled with `\0` too.",

    # Cell 2: sizeof against strlen
    r'char a[20] = "hello";':
        r"Make a `char` array of size 20 that holds a 5-letter word. The array is bigger than the word, so the size and the length differ.",
    r'char b[] = "hello";':
        r"Make a `char` array and let the compiler pick the size. It counts the 5 letters and the end marker `\0`, so the array fits the text exactly.",
    r'printf("%zu %zu | %zu %zu\n", sizeof a, strlen(a), sizeof b, strlen(b));':
        r"Print two numbers for each array. `sizeof` is the number of bytes the array takes. `strlen` counts the characters before the first `\0`. `%zu` is the print code for both, since each is a size.",

    # Cell 3: \0 ends the string early
    r'char s[] = "ab\0cd";':
        r"Make an array with a `\0` in the middle. The compiler stores all five characters, the `\0` included, then adds a final `\0`. That makes 6 bytes, but every string function stops at the first `\0`.",
    r'printf("%zu %zu %s %s\n", sizeof s, strlen(s), s, s + 3);':
        r"Print the array size, then the string length. `%s` prints text up to the first `\0`. `s + 3` is the address of the fourth slot, so the second `%s` starts at `c`.",

    # Cell 4: scanf with %s
    r"// input: Ada Lovelace":
        r"A comment, not code. It says what the user types when the program runs. `scanf` will see two words.",
    r"char first[20];":
        r"Make an array of 20 `char` to hold one word. Its slots hold garbage until `scanf` fills them.",
    r"""scanf("%19s", first);          /* 19: at most 19 chars plus the '\0' */""":
        r"Read one word from the keyboard into `first`. `%s` reads text up to the next space. The `19` limits it to 19 characters, so the `\0` still fits in 20 slots. No `&` is needed, because an array name already is an address. The second word stays unread.",
    r'printf("[%s]\n", first);':
        r"Print the word between square brackets. The brackets show exactly where the text starts and ends.",

    # Cell 5: fgets
    r"char line[40];":
        r"Make an array of 40 `char` to hold a whole line.",
    r"fgets(line, sizeof line, stdin);":
        r"Read a line, spaces included, into `line`. `sizeof line` caps the read at the array size. `stdin` is the keyboard. `fgets` keeps the new line character at the end if the line fits.",
    r'printf("[%s] %zu\n", line, strlen(line));':
        r"Print the line in brackets, then its length. The closing bracket lands on the next row if the new line is kept. The length counts that new line.",
    r"""line[strcspn(line, "\n")] = '\0';     /* cut at the new line, if any */""":
        r"Remove the new line. `strcspn` gives the position of the first `\n`, or the length if there is none. Writing `\0` there ends the string one character earlier.",

    # Cell 6: walk to '\0'
    r'char name[] = "Satyanarayana";':
        r"Make an array that holds the name. The size is picked from the text.",
    r"int length = 0, count = 0;":
        r"Make two counters that start at 0. `length` counts all characters. `count` counts the letter `a`.",
    r"for (int i = 0; name[i] != '\0'; i++) {":
        r"Walk the array one slot at a time, and stop at the `\0` that ends the string. `!=` means 'is not equal to'. `'\0'` with single quotes is the character with value 0. `name[i]` is the character in slot `i`.",
    r"length++;":
        r"Count one more character. `++` means 'add 1 to this variable'.",
    r"if (name[i] == 'a')":
        r"Test whether this character is the letter `a`. Single quotes mean one character. Double quotes would mean a string.",
    r"count++;":
        r"Count one more `a`.",
    r"""printf("Length = %d, a's = %d\n", length, count);""":
        r"Print both counters. Each `%d` takes the next value in order.",

    # Cell 7: palindrome
    r'char w[] = "level";':
        r"Make an array that holds the word to test.",
    r"int n, ok = 1;":
        r"Make `n` for the length, and `ok` as a flag. `ok` starts at 1 for 'yes'. The code sets it to 0 when it finds a mismatch.",
    r"for (n = 0; w[n] != '\0'; n++)":
        r"Find the length: step `n` forward until `w[n]` is the `\0`. `n` is made before the loop, so it keeps its value after the loop ends.",
    r";                                   /* empty body: only n moves */":
        r"An empty body. The loop has no work to do besides moving `n`. The `;` alone is a statement that does nothing.",
    r"for (int i = 0; i < n / 2; i++)":
        r"Compare pairs from the two ends. Only the first half needs a visit, because each step checks one pair. `n / 2` is a whole-number division.",
    r"if (w[i] != w[n - 1 - i])":
        r"Compare the character at `i` with its mirror from the end. The last character is at `n - 1`, so the mirror of `i` is `n - 1 - i`.",
    r"ok = 0;":
        r"Record the mismatch. The flag never goes back to 1.",
    r'printf("%s %s\n", w, ok ? "is a palindrome" : "is not a palindrome");':
        r"Print the word and a verdict. `ok ? a : b` picks `a` when `ok` is non-zero, and `b` when it is 0.",

    # Cell 8: a character is a number
    r'char s[] = "Hello, C!";':
        r"Make an array that holds its own copy of the text. The code may change the letters of an array. Idea 7 shows a text that the code may not change.",
    r"for (int i = 0; s[i]; i++)":
        r"Walk to the end. The test `s[i]` alone is true for any non-zero character, and false for `\0`. So the loop stops at the end marker.",
    r"if (s[i] >= 'a' && s[i] <= 'z')":
        r"Test whether the character is a lowercase letter. `&&` means 'and'. Characters are numbers, and the letters `a` to `z` are in one run of numbers.",
    r"s[i] = s[i] - 'a' + 'A';":
        r"Turn the letter into its capital. `s[i] - 'a'` is the place in the alphabet. Adding `'A'` gives the capital at the same place.",
    r'printf("%s\n", s);':
        r"Print the changed text.",

    # Cell 9: strcpy and strcat
    r"char name1[20], name2[10];":
        r"Make two arrays. They hold garbage until the copies below fill them. `name1` is large enough to hold both names joined. `strcat` does not check the room, so the size matters.",
    r'strcpy(name1, "Amit ");':
        r"Copy the text, with its `\0`, into `name1`. You cannot use `=` on arrays, so `strcpy` does the copy.",
    r'strcpy(name2, "Roy");':
        r"Copy a second word into `name2`.",
    r"strcat(name1, name2);":
        r"Add the text of `name2` to the end of `name1`. It starts writing at the old `\0`, and it adds a new `\0` at the end.",
    r'printf("%s %zu\n", name1, strlen(name1));':
        r"Print the joined text and its length.",

    # Cell 10: = on a pointer copies an address
    r'char s[] = "cat";':
        r"Make an array that holds its own copy of the text.",
    r"char *t = s;            /* copies the address, not the letters */":
        r"Make a pointer `t`. Here `*` in a declaration means `t` holds the address of a `char`. The array name `s` gives the address of its first letter, so `t` points at the letters of `s`. No letter is copied.",
    r"t[0] = 'b';":
        r"Change the first letter through `t`. It is the first letter of `s`, because both names lead to the same letters.",
    r'printf("%s %s\n", s, t);':
        r"Print the text through both names. They match, which shows that there is only one string.",

    # Cell 11: strcmp
    r'printf("%d %d %d %d\n", strcmp("cat", "cat") == 0, strcmp("cat", "cow") < 0,':
        r"Print test results. `strcmp` returns 0 for equal texts, a negative number if the first comes earlier, and a positive number if it comes later. It compares character by character. Each `==` or `<` test gives 1 for true or 0 for false.",
    r'strcmp("cat", "ca") > 0, strcmp("Zoo", "apple") < 0);':
        r"The same line, continued. A longer text with the same start comes later. A capital letter has a smaller number than a lowercase letter, so `Zoo` comes before `apple`.",

    # Cell 12: == on arrays
    r"// warns: -Warray-compare, -Wtautological-compare":
        r"A comment, not code. It lists the compiler warnings that this cell triggers. The warnings point at the mistake in the next lines.",
    r'char str1[] = "Hello", str2[] = "Hello";':
        r"Make two separate arrays with the same text. They are two blocks of memory, so they have two addresses.",
    r'printf("%s %s\n", str1 == str2 ? "Equal" : "Unequal",':
        r"This is the mistake. `==` on two arrays compares their addresses, not their letters. The addresses differ, so the test is always false.",
    r'strcmp(str1, str2) == 0 ? "Equal" : "Unequal");':
        r"The right test. `strcmp` compares the letters, and returns 0 when they all match.",

    # Cell 13: char * and a literal
    r'char *p = "abc";':
        r"Make a pointer `p`. It holds the address of the first letter of the text `abc`. The text itself lives in memory the program must not change.",
    r'printf("%s %s %c\n", p, p + 1, *(p + 2));':
        r"Print from three places. `%s` prints from an address up to the `\0`. `p + 1` is one letter on. `*(p + 2)` is the character at that address, and `%c` prints one character.",

    # Cell 14: a copy, one step a line
    r"#include <stdio.h>":
        r"Copy in the standard header that declares `printf`. Without it, the compiler does not know `printf`.",
    r"void copy_index(char dst[], const char src[])":
        r"Start a copy function that uses an index. `dst` is the text to fill, and `src` is the text to read. An array parameter is an address, so the function writes in the caller's array. `const` promises not to change `src`.",
    r"int i = 0;":
        r"Start at slot 0. `i` is made before the loop, because the last line of the function still needs it.",
    r"while (src[i] != '\0') {":
        r"Go on while the character at `i` is a real character, not the end marker.",
    r"dst[i] = src[i];":
        r"Copy one character to the same slot of the other text.",
    r"i++;":
        r"Move on to the next slot.",
    r"dst[i] = '\0';       /* the loop stopped before copying it */":
        r"Write the end marker. `i` is now the slot after the last letter. Without this line, `dst` is not a string.",
    r"void copy_ptr(char *dst, const char *src)":
        r"Start the same function with pointers. `char *dst` as a parameter means the same as `char dst[]`.",
    r"while (*src != '\0') {":
        r"Go on while `src` points at a real character. `*src` is the character at that address.",
    r"*dst = *src;":
        r"Copy the character `src` points at into the place `dst` points at.",
    r"dst++;":
        r"Move `dst` one place on.",
    r"src++;":
        r"Move `src` one place on, so both pointers stay in step.",
    r"*dst = '\0';":
        r"Write the end marker. `dst` already points at the place after the last letter.",
    r"int main(void)":
        r"Start the program. `main` is where C begins running. `void` says it takes no arguments.",
    r"char a[8], b[8];":
        r"Make two arrays of 8 `char`. Each has room for the word and its `\0`.",
    r'copy_index(a, "cat");':
        r"Fill `a` with the index version.",
    r'copy_ptr(b, "dog");':
        r"Fill `b` with the pointer version.",
    r'printf("%s %s\n", a, b);':
        r"Print both copies, to check both functions.",
    r"return 0;":
        r"End `main` and report success. 0 means no error.",

    # Cell 15: library functions by hand
    r"int my_strlen(const char *s)":
        r"Start your own `strlen`. The parameter `s` holds the address of the first character. `const` promises the function will not change the text.",
    r"int n = 0;":
        r"Start a counter at 0.",
    r"while (*s++ != '\0')":
        r"Read the character `s` points at, then move `s` one on. `*s++` uses the old address, then adds 1. The loop stops when the character read is `\0`.",
    r"n++;":
        r"Count one character.",
    r"return n;":
        r"Give back the count. It excludes the `\0`.",
    r"void my_strcpy(char *dst, const char *src)":
        r"Start your own `strcpy`. `dst` is the address to write to. `src` is the address to read from, and is `const` because the function only reads it.",
    r"while ((*dst++ = *src++) != '\0')":
        r"Copy one character, then test it. `*src++` reads a character and moves `src` on. `*dst++ =` stores it and moves `dst` on. The test is on the stored character, so the loop stops after it copies the `\0`.",
    r";                        /* copies the '\0' too, then stops */":
        r"An empty body. All the work is in the loop test. The `;` alone is a statement that does nothing.",
    r"char buf[16];":
        r"Make an array of 16 `char`, not yet filled. It is large enough for the copy and its `\0`.",
    r'my_strcpy(buf, "pointer");':
        r"Copy the text into `buf`. The function got the address of `buf`, so it fills the caller's array.",
    r'printf("%s %d\n", buf, my_strlen(buf));':
        r"Print the copy and its length, to check both functions.",

    # Cell 16: ctype.h
    r"#include <ctype.h>":
        r"Copy in the header for character tests: `isalpha`, `isdigit` and `toupper`.",
    r'const char *s = "R2-D2 says hi";':
        r"Make a pointer to the text. `const` says the characters may not be changed. `s[i]` still reads them.",
    r"int letters = 0, digits = 0;":
        r"Make two counters that start at 0.",
    r"for (int i = 0; s[i]; i++) {":
        r"Walk the text until the `\0`. The test `s[i]` is false only for `\0`.",
    r"if (isalpha((unsigned char)s[i])) letters++;":
        r"Count the character if it is a letter. `isalpha` returns non-zero for letters. The cast `(unsigned char)` is the form the library expects, which avoids trouble with negative values.",
    r"if (isdigit((unsigned char)s[i])) digits++;":
        r"Count the character if it is a digit from 0 to 9.",
    r"""printf("%d %d %c\n", letters, digits, toupper('q'));""":
        r"Print both counts, then the capital of `q`. `toupper` returns the capital form of a letter, and `%c` prints it as a character.",

    # Cell 17: a trace exercise
    r'char s1[] = "beautiful big sky country", s2[] = "how now brown cow";':
        r"Make two arrays with text. The next lines cut, copy and join them at positions inside the text.",
    r'printf("%zu\n", strlen(s1));':
        r"Print the length of the first text.",
    r'printf("%zu\n", strlen(s2 + 8));':
        r"Print the length of the text from slot 8 on. `s2 + 8` is the address of the ninth character, so the string starts there.",
    r'printf("%d\n", strcmp(s1, s2) < 0);':
        r"Print 1 if `s1` comes before `s2`, and 0 if not. The first letters decide.",
    r'printf("%s\n", s1 + 10);':
        r"Print the text from slot 10 on. This shows the part that the `strcpy` below replaces.",
    r"strcpy(s1 + 10, s2 + 8);":
        r"Copy the tail of `s2` over `s1` from slot 10 on. The copy brings its own `\0`, so `s1` ends where the copy ends.",
    r'strcat(s1, "s!");':
        r"Add the text `s!` to the end of `s1`. It starts at the new `\0`.",
    r'printf("%s\n", s1);':
        r"Print the final `s1`.",

    # Cell 18: escapes
    r'char try[] = "1234567890\n";':
        r"Make an array that holds ten digits and a new line. `\n` is one character. The compiler adds a `\0` after it.",
    r'char check[100] = "12345678\090";':
        r"Make an array of 100 slots. An escape such as `\0` takes up to three octal digits, 0 to 7. `9` is not an octal digit, so the escape is only `\0`. The array holds `12345678`, a `\0`, then `90`. String functions stop at that first `\0`.",
    r'printf("%zu %zu %zu\n", sizeof try, strlen(try), strlen(check));':
        r"Print three numbers. `sizeof try` is the bytes the array takes. `strlen(try)` counts up to the first `\0`. `strlen(check)` also stops at the first `\0`, which comes early.",
}
