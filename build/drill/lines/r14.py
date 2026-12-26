"""
LINES · C DRILL · ROUND 14 (files and the command line)
One plain-English reading for every code line the round 14 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: reading words from stdin
    r"// input: the quick brown ⏎ fox":
        r"A comment, not code. It shows what the user types, with a line break after `brown`. `scanf` treats a line break like a space.",
    r"char word[32];":
        r"Make an array of 32 `char` to hold one word at a time.",
    r"int words = 0;":
        r"Start a counter at 0.",
    r'while (scanf("%31s", word) == 1)':
        r"Read one word per turn. `%s` reads text up to the next space or line break. `31` keeps it inside the 32 slots, with room for the `\0`. `word` is an array, so it needs no `&`. `scanf` returns how many items it read, so `== 1` fails at the end of the input.",
    r"words++;":
        r"Count one more word. Here each successful read is one word. The character loop further down uses the same line, once at the first letter of each word.",
    r'printf("%d words, last: %s\n", words, word);':
        r"Print the count, and the last word. `word` still holds the last text, because the failed read left it alone.",

    # Cell 2: fopen and fclose
    r'FILE *f = fopen("data.txt", "r");':
        r'Open a file for reading. `FILE` is the type of a stream, and `*` means `f` holds an address of one. `fopen` takes the file name and a mode: `"r"` is read. It returns `NULL` if the file cannot be opened.',
    r"if (f == NULL) {":
        r"Check for failure before any use. A missing name, a missing folder or no permission all give `NULL`. A file function given `NULL` has undefined behaviour and usually crashes.",
    r"/* the file is missing, or not readable: handle it */":
        r"A comment, not code. It marks where your code reports the problem and stops.",
    r"/* … use f … */":
        r"A comment, not code. It marks where the reads or writes go.",
    r"fclose(f);":
        r"Close the file. Written text can wait in memory, and `fclose` sends it to the file. A program that crashes before this line can lose the end of what it wrote.",

    # Cell 3: writing and appending
    r'FILE *f = fopen("marks.txt", "w");':
        r'Open a file for writing. Mode `"w"` empties the file first, or creates it. An old file of that name loses its contents the moment this line runs.',
    r"if (f == NULL) return 1;":
        r"Stop at once if the file did not open. A non-zero return tells the system that the program failed.",
    r'fprintf(f, "%s %d\n", "Asha", 81);':
        r"Write one line to the file. `fprintf` works like `printf`, with the stream named first. `%s` takes the text and `%d` the number.",
    r'fprintf(f, "%s %d\n", "Bo", 67);':
        r"Write a second line the same way.",
    r'fputs("Cyd 90\n", f);':
        r"Write a ready-made line. `fputs` takes the text first and the stream second, and adds no new line of its own.",
    r'f = fopen("marks.txt", "a");               /* add to the end */':
        r'Reopen the same file in append mode. `"a"` keeps the old contents and puts new writes at the end. The earlier lines closed the file first, so this call reuses the variable `f`.',
    r'fprintf(f, "Dev %d\n", 74);':
        r"Add one more line at the end of the file.",
    r'f = fopen("marks.txt", "r");':
        r"Reopen the file for reading. A read starts at the beginning, and it sees the lines that were written and closed.",
    r"char name[16];":
        r"Make an array of 16 `char` to hold each name read.",
    r"int m, total = 0, n = 0;":
        r"Make three variables. `m` holds one mark. `total` adds up the marks. `n` counts the students.",
    r'while (fscanf(f, "%15s %d", name, &m) == 2) {':
        r"Read one name and one number per turn. `fscanf` is `scanf` with a stream. `15` keeps the name inside the array. `&m` is the address of `m`. `fscanf` returns how many values it stored, so `== 2` ends the loop when a full line can no longer be read.",
    r"total += m;":
        r"Add this mark to the total. `+=` means 'add to'.",
    r"n++;":
        r"Count one more student.",
    r'printf("%d students, average %.2f\n", n, (double)total / n);':
        r"Print the count and the average. `(double)` is a cast. It turns the total into a decimal number first, so the division keeps its decimals. `%.2f` prints two digits after the point.",

    # Cell 4: print a file, character by character
    r'FILE *f = fopen("t.txt", "w");':
        r"Open a file for writing, so the next lines can put known text in it.",
    r'fputs("one two\nthree\n", f);':
        r"Write two lines of text, so the file holds something to read back.",
    r'f = fopen("t.txt", "r");':
        r"Reopen the file for reading, from the start.",
    r"int c;":
        r"Make `c` to hold one character. It is an `int`, not a `char`, so it can hold the end-of-file value apart from every real character.",
    r"while ((c = fgetc(f)) != EOF)":
        r"Read one character per turn, and stop at the end. `fgetc` returns the next character, or `EOF`, a value no character has. The brackets round `c = fgetc(f)` are required, so the read happens before the test.",
    r"putchar(c);":
        r"Print that one character on the screen. A new line in the file is a character too, so the lines break in the same places.",

    # Cell 5: count characters, lines and words
    r"int c, chars = 0, lines = 0, words = 0, in_word = 0;":
        r"Make `c` as before, three counters at 0, and `in_word`. `in_word` is a flag: 1 while the loop is inside a word.",
    r"while ((c = fgetc(f)) != EOF) {":
        r"The same loop as before. The braces hold several steps for each character.",
    r"chars++;":
        r"Count the character.",
    r"if (c == '\n')":
        r"Test for the end of a line. Single quotes mean one character.",
    r"lines++;":
        r"Count one more line.",
    r"if (c == ' ' || c == '\n')":
        r"Test whether the character is a gap between words. `||` means 'or'.",
    r"in_word = 0;":
        r"Record that the loop is outside a word.",
    r"else if (!in_word) {":
        r"The character is not a gap. If the loop was outside a word, a new word starts here. `!` means 'not'. Without the flag, every letter would count as a word.",
    r"in_word = 1;":
        r"Record that the loop is now inside a word.",
    r"words++;":
        r"Count one more word. Here each successful read is one word. The character loop further down uses the same line, once at the first letter of each word.",
    r'printf("%d lines, %d words, %d characters\n", lines, words, chars);':
        r"Print the three counts.",

    # Cell 6: fgets
    r'FILE *f = fopen("poem.txt", "w");':
        r"Open a file for writing, so the next line can put known text in it.",
    r'fputs("roses are red\nviolets are blue\n", f);':
        r"Write two lines of text into the file.",
    r'f = fopen("poem.txt", "r");':
        r"Reopen the file for reading.",
    r"char line[64];":
        r"Make an array of 64 `char` that holds one line at a time.",
    r"int n = 0;":
        r"Start the line number at 0.",
    r"while (fgets(line, sizeof line, f) != NULL) {":
        r"Read one line per turn into `line`. `sizeof line` caps the read at the array size. `fgets` returns `NULL` at the end of the file, so the return value is the loop test.",
    r"""line[strcspn(line, "\n")] = '\0';""":
        r"Remove the new line that `fgets` kept. `strcspn` gives the position of the first `\n`. Writing `\0` there ends the string one character earlier.",
    r'printf("%d: %s (%zu)\n", ++n, line, strlen(line));':
        r"Print the line number, the text and its length. `++n` adds 1 to `n` first, then uses the new value, so the first line is number 1. `%zu` is the print code for a length.",

    # Cell 7: fscanf stops at a bad item
    r'FILE *f = fopen("nums.txt", "w");':
        r"Open a file for writing, so the next line can put test data in it.",
    r'fputs("10 20 x 30\n", f);':
        r"Write a line that has a bad item, the letter `x`, among the numbers.",
    r'f = fopen("nums.txt", "r");':
        r"Reopen the file for reading. The file was closed, so the text written above is saved in it.",
    r"int x, sum = 0, count = 0;":
        r"Make `x` for each number read, and two counters at 0.",
    r'while (fscanf(f, "%d", &x) == 1) {':
        r"Read one whole number per turn. `fscanf` returns how many values it stored, so the loop stops at the first item that is not a number. That item stays unread.",
    r"sum += x;":
        r"Add the number to the sum.",
    r"count++;":
        r"Count one more number.",
    r'printf("%d numbers, sum %d\n", count, sum);':
        r"Print how many numbers were read, and their sum. The numbers after the bad item are never read.",

    # Cell 8: the feof trap
    r'FILE *f = fopen("ab.txt", "w");':
        r"Open a file for writing, so the next line can put test data in it.",
    r'fputs("a\nb\n", f);':
        r"Write two lines, `a` and `b`. The faulty loop below reads them back.",
    r'f = fopen("ab.txt", "r");':
        r"Reopen the file for reading.",
    r"char buf[16];":
        r"Make an array of 16 `char` to hold each line.",
    r"while (!feof(f)) {                      /* wrong */":
        r"This is the mistake. `feof` turns true only after a read has already failed at the end. So after the last line, the test is still false, and the loop runs one time too many.",
    r"fgets(buf, sizeof buf, f);":
        r"Read a line. At the end of the file, this call fails and leaves `buf` as it was. Its return value is ignored here.",
    r'printf("%s", buf);':
        r"Print the line. After the failed read, it prints the old line a second time.",

    # Cell 9: argc and argv
    r"// args: in.txt 5 -v":
        r"A comment, not code. It shows the words typed after the program name when you start it.",
    r"#include <stdio.h>":
        r"Copy in the standard header that declares `printf`. Without it, the compiler does not know `printf`.",
    r"#include <stdlib.h>":
        r"Copy in the header that declares `atoi`, which turns text into a number.",
    r"int main(int argc, char *argv[])":
        r"Start the program so that it can see its command line. `argc` is the count of words, and the program name counts as one. `argv` is an array of strings: `char *` is the address of the first character of a text.",
    r'printf("argc = %d\n", argc);':
        r"Print the number of words.",
    r"for (int i = 1; i < argc; i++)":
        r"Visit each word after the program name. The loop starts at 1, because `argv[0]` is the program's own name.",
    r'printf("argv[%d] = %s\n", i, argv[i]);':
        r"Print the position and the text of each word. `argv[i]` is a string, so `%s` prints it.",
    r"if (argc > 2)":
        r"Check that the third word exists before you read it. Reading `argv[2]` without this check could read past the end.",
    r'printf("as a number: %d\n", atoi(argv[2]) * 2);':
        r'Turn the text `argv[2]` into a number with `atoi`, then double it. Every argument is text, so `"5"` is not 5 until `atoi` converts it.',
    r"return 0;":
        r"End `main` and report success. 0 means no error.",

    # Cell 10: exit status and stderr
    r"#include <string.h>":
        r"Copy in the header that declares `strerror`.",
    r"#include <errno.h>":
        r"Copy in the header that declares `errno`, the variable where a failed call leaves its reason.",
    r"int main(void)":
        r"Start the program. `main` is where C begins running. `void` says it takes no arguments.",
    r'FILE *f = fopen("no-such-file.txt", "r");':
        r"Try to open a file that does not exist, on purpose. `fopen` fails and returns `NULL`.",
    r'fprintf(stderr, "cannot open no-such-file.txt\n");':
        r"Write the error message to `stderr`, the stream for errors. It reaches the screen even when normal output goes to a file.",
    r'printf("reason: %s\n", strerror(errno));':
        r"Print the reason. `errno` holds a code for what went wrong, and `strerror` turns the code into words. This one goes to normal output so the lesson can show it.",
    r"return EXIT_FAILURE;":
        r"End `main` with the failure status. A script that ran the program can read it. `EXIT_FAILURE` is a name from `stdlib.h` for a non-zero value.",
    r"return EXIT_SUCCESS;":
        r"End `main` with the success status. The failure branch returns first, so this line runs only if the open worked. Here the file is missing, so it never runs.",

    # Added 2026-12-25 with the lesson’s last part
    r'''int marks[3] = {70, 1000000, -5}, back[3] = {0};''':
        r'''Two arrays of 3 ints. `marks` goes out to the file, and `back` receives what comes in.''',
    r'''FILE *f = fopen("marks.bin", "wb");''':
        r'''Open a file for writing bytes. The `b` means binary. On Linux it changes nothing. On Windows, text mode would alter some bytes.''',
    r'''size_t put = fwrite(marks, sizeof marks[0], 3, f);''':
        r'''Copy 3 items of 4 bytes each from `marks` to the file. The array name is already an address. The call returns the number of items written, as a `size_t`.''',
    r'''f = fopen("marks.bin", "rb");''':
        r'''Open the same file for reading bytes.''',
    r'''size_t got = fread(back, sizeof back[0], 3, f);''':
        r'''Copy 3 items from the file into `back`. The four arguments mean the same as in `fwrite`. The call returns how many items really came in.''',
    r'''printf("%zu out, %zu in: %d %d %d\n", put, got, back[0], back[1], back[2]);''':
        r'''Print both counts and the three values. `%zu` is the format for `size_t`. The values came back exactly.''',
    r'''struct student { char name[12]; int mark; };''':
        r'''A record with a fixed size: 12 bytes of name and 4 of mark. The name is an array inside the record, not a pointer to text elsewhere.''',
    r'''struct student all[3] = {{"Asha", 81}, {"Bo", 67}, {"Cyd", 90}}, s;''':
        r'''Three records to save, and one empty record `s` to read into.''',
    r'''FILE *f = fopen("class.bin", "wb");''':
        r'''Open the class file for writing bytes.''',
    r'''fwrite(all, sizeof all[0], 3, f);''':
        r'''Write all three records with one call.''',
    r'''f = fopen("class.bin", "rb");''':
        r'''Open it again for reading.''',
    r'''while (fread(&s, sizeof s, 1, f) == 1)''':
        r'''Read one record per pass into `s`. `&s` is its address. `fread` returns 1 while a whole record came in, and 0 at the end of the file.''',
    r'''printf("%s %d\n", s.name, s.mark);''':
        r'''Print the record that was just read.''',
    r'''fseek(f, 2 * (long)sizeof s, SEEK_SET);''':
        r'''Jump to the byte where record 2 starts, counted from the start of the file. The position is a `long`, so the size is cast to `long` first.''',
    r'''if (fread(&s, sizeof s, 1, f) == 1)''':
        r'''Read one record from there, and check that it arrived.''',
    r'''printf("record 2: %s\n", s.name);''':
        r'''Print its name. Records count from 0, so record 2 is the third one.''',
}
