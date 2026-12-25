"""
LINES · C DRILL · ROUND 4 (decisions and the maths library)
One plain-English reading for every code line the round 4 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    r'''if (condition)''':
        r'''The shape of a decision. The `if` tests the condition in brackets. C counts any non-zero value as true and 0 as false.''',
    r'''statement;          /* runs only when condition is non-zero */''':
        r'''The one statement that runs only when the condition is true. If the condition is false, C skips it. The text between `/*` and `*/` is a comment.''',
    r'''int temp = 104, emergency = 0;''':
        r'''Make a temperature and a flag. `emergency` starts at 0, meaning "no emergency yet".''',
    r'''if (temp > 100) {''':
        r'''Test whether the temperature is above 100. The `{` opens a block: every line up to the matching `}` runs only when the test is true. You need a block when two or more lines depend on one test.''',
    r'''printf("Emergency\n");''':
        r'''Print a warning. It sits inside the block, so it runs only when `temp > 100`.''',
    r'''emergency = 1;''':
        r'''Set the flag. This line is in the same block, so it also runs only when the test is true.''',
    r'''printf("emergency=%d\n", emergency);''':
        r'''Print the flag. It is after the block, so it always runs. The output shows 1, because 104 is above 100.''',
    r'''int num = 5;''':
        r'''Make the number to test.''',
    r'''if (num % 2 == 0)''':
        r'''Test whether the remainder of `num / 2` is 0. That is the check for an even number.''',
    r'''printf("%d is even\n", num);''':
        r'''Runs when the number is even. With no braces after the `if`, only this one line depends on the test.''',
    r'''else''':
        r'''`else` gives the other path: it runs when the `if` test was false.''',
    r'''printf("%d is odd\n", num);''':
        r'''Runs for an odd number. 5 is odd, so this is the line that prints.''',
    r'''int j = 0, y = 6, k = 10;''':
        r'''Make three variables. `y` is 6, so the test below will fail.''',
    r'''if (y == 5) {''':
        r'''`y == 5` is false, so C skips the whole block that follows.''',
    r'''k++;''':
        r'''Skipped line: this would add 1 to `k`. It sits in the block that does not run.''',
    r'''j = k * k;''':
        r'''Skipped line: this would store `k` times `k` in `j`.''',
    r'''} else''':
        r'''The block ends and `else` begins. With one statement after it, no braces are needed.''',
    r'''j = k;''':
        r'''This runs, because the test failed. `j` becomes 10, and `k` stays 10.''',
    r'''printf("%d %d\n", j, k);''':
        r'''Print both numbers to show which branch ran: `10 10` means `k++` never ran.''',
    r'''int marks = 85;''':
        r'''Make a mark to grade.''',
    r'''if (marks >= 90)''':
        r'''Test the highest grade first. 85 is not 90 or more, so go to the next test.''',
    r'''printf("A\n");''':
        r'''Would print A. It does not run.''',
    r'''else if (marks >= 80)''':
        r'''`else if` tries a second test only when the first one failed. 85 is 80 or more, so this one is true.''',
    r'''printf("B\n");''':
        r'''Print B. The chain now stops: no later test is looked at.''',
    r'''else if (marks >= 70)''':
        r'''A third test. It never runs here, because the one above matched.''',
    r'''printf("C\n");''':
        r'''Would print C. It does not run.''',
    r'''printf("F\n");''':
        r'''The final `else` catches every mark that no test matched, and prints F.''',
    r'''if (marks >= 60)''':
        r'''A chain in the wrong order: this test comes first, and 85 is 60 or more, so it matches.''',
    r'''printf("D\n");''':
        r'''Prints D. Every mark of 60 or more ends here, so the chain below can never print A.''',
    r'''else if (marks >= 90)''':
        r'''This test can never be reached for any mark of 60 or more. Put the strictest test first.''',
    r'''// input: -20''':
        r'''A note: the keyboard input for this example is -20.''',
    r'''// warns: -Wdangling-else, -Wparentheses''':
        r'''A note: the compiler warns about this code, because the layout hides what `else` belongs to.''',
    r'''int x;''':
        r'''Make an int to receive the number.''',
    r'''scanf("%d", &x);''':
        r'''Read a whole number from the keyboard into `x`. The `&` gives `scanf` the address of `x`, so it can store the value there.''',
    r'''if (x >= 0)''':
        r'''The outer test. -20 is not 0 or more, so it is false.''',
    r'''if (x <= 100)''':
        r'''The inner test. Without braces, this whole inner `if`, with the `else` below it, is the one statement that the outer `if` controls.''',
    r'''printf("ABC\n");''':
        r'''Would print ABC. It runs only when both tests are true.''',
    r'''printf("XYZ\n");''':
        r'''This `else` is indented as if it belonged to the outer `if`. But C attaches an `else` to the nearest `if`, the inner one. So with -20 the outer test fails, and this line is skipped. The program prints only the line below.''',
    r'''printf("done\n");''':
        r'''Always runs, because it is not part of any `if`. It is the only line that prints for -20.''',
    r'''if (x >= 0) {''':
        r'''The fix: braces around the outer `if` body. The `else` now belongs to the outer `if`, and -20 prints XYZ.''',
    r'''// warns: -Wempty-body''':
        r'''A note: the compiler warns that the `if` has an empty body.''',
    r'''int x = 0;''':
        r'''Make `x` and set it to 0.''',
    r'''if (2 != 1 + 1);''':
        r'''The `;` right after the brackets is an empty statement. The `if` controls nothing, and the test result does not matter.''',
    r'''x = 5;''':
        r'''Always runs, because the `if` does not hold it. `x` becomes 5.''',
    r'''printf("%d\n", x);''':
        r'''Print `x`. It shows 5, even though the `if` test is false.''',
    r'''// warns: -Wbool-compare, -Wparentheses''':
        r'''A note: the compiler warns about this comparison.''',
    r'''// clang rejects''':
        r'''A note: clang refuses to compile this code. gcc only warns, so the OUT cell shows the result from gcc.''',
    r'''int x = 50;''':
        r'''Make `x` and set it to 50.''',
    r'''if (0 < x < 10)''':
        r'''The test reads like "x is between 0 and 10", but C works left to right. `0 < x` gives 1, and then `1 < 10` is true, so the test is always true.''',
    r'''printf("in range\n");''':
        r'''Prints "in range" for 50, which is wrong.''',
    r'''printf("out of range\n");''':
        r'''Would print "out of range". It never runs.''',
    r'''int y = 1900;''':
        r'''Make a year to test for a leap year.''',
    r'''printf("%d ", (y % 4 == 0 && y % 100 != 0) || y % 400 == 0);''':
        r'''Print 1 or 0 for the leap-year rule. `||` means "or". 1900 is a multiple of 4 and of 100, so the `&&` part gives 0. 1900 is not a multiple of 400, so the result is 0. The format ends in a space, so the next result follows on this line.''',
    r'''y = 2000;''':
        r'''Change the year to 2000. This stores a new value in the same variable.''',
    r'''printf("%d\n", (y % 4 == 0 && y % 100 != 0) || y % 400 == 0);''':
        r'''Print the rule again. 2000 is a multiple of 100, so the `&&` part gives 0 again. But 2000 is a multiple of 400, so `||` gives 1.''',
    r'''int choice = 2;''':
        r'''Make the menu choice.''',
    r'''switch (choice) {''':
        r'''`switch` compares `choice` with each `case` below. The block `{` that follows holds the cases.''',
    r'''case 1:''':
        r'''A case label: the code that follows runs when `choice` is 1.''',
    r'''printf("Check balance\n");''':
        r'''Would print "Check balance" for choice 1.''',
    r'''break;''':
        r'''`break` leaves the switch. Without it, C goes on into the next case.''',
    r'''case 2:''':
        r'''The label for choice 2. This one matches.''',
    r'''printf("Deposit\n");''':
        r'''Prints "Deposit".''',
    r'''default:''':
        r'''`default` runs when no case matched. It is the `else` of a switch.''',
    r'''printf("Invalid choice\n");''':
        r'''Would print "Invalid choice". It does not run here.''',
    r'''char ch = 'E';''':
        r'''Make a character to test.''',
    r'''switch (ch) {''':
        r'''Switch on a character. A case label can be a character like `'a'`, because a character is a number.''',
    r'''case 'a': case 'e': case 'i': case 'o': case 'u':''':
        r'''Five labels in a row, with no code between them. Any of the five lower-case vowels lands on the same code below.''',
    r'''case 'A': case 'E': case 'I': case 'O': case 'U':''':
        r'''Five more labels for the upper-case vowels. Because there is no `break` above, all ten labels share the one block below. `'E'` matches here.''',
    r'''printf("%c is a vowel\n", ch);''':
        r'''Prints the character and the word "vowel". `%c` prints one character.''',
    r'''printf("%c is a consonant\n", ch);''':
        r'''The `default` line: any other letter is called a consonant.''',
    r'''// warns: -Wimplicit-fallthrough''':
        r'''A note: the compiler warns that a case falls through into the next one.''',
    r'''int n = 2;''':
        r'''Make the number to switch on.''',
    r'''switch (n) {''':
        r'''Switch on `n`. Its value is 2, so C jumps to `case 2`.''',
    r'''case 1: printf("one ");''':
        r'''Case 1 prints "one ". It is skipped, since `n` is 2.''',
    r'''case 2: printf("two ");''':
        r'''Case 2 matches and prints "two ". There is no `break`, so C does not stop here.''',
    r'''case 3: printf("three ");''':
        r'''Falls through into case 3 and prints "three ".''',
    r'''case 4: printf("four ");''':
        r'''Case 4 is skipped, because the `break` above ends the switch first.''',
    r'''printf("\n");''':
        r'''Print a newline to end the output line, after the switch.''',
    r'''#include <stdio.h>''':
        r'''Paste in the header that declares `printf`. This cell is a whole program, so it lists its own headers.''',
    r'''#include <math.h>''':
        r'''Paste in the header for maths functions, such as `sqrt` and `pow`.''',
    r'''int main(void) {''':
        r'''The program starts here. The lesson shows this cell whole, because the frame from round 1 does not include `math.h`.''',
    r'''int x1 = 3, y1 = 4, x2 = 2, y2 = 7;''':
        r'''Make two points, each as two whole numbers.''',
    r'''double dist = sqrt(pow(x2 - x1, 2) + pow(y2 - y1, 2));''':
        r'''Work out the distance between two points. `pow(a, 2)` squares `a`. The two squares add up, and `sqrt` takes the square root.''',
    r'''printf("%f %.1f %.1f\n", dist, fabs(-2.5), pow(2, 10));''':
        r'''Print the distance, then `fabs(-2.5)`, the size of -2.5 without its sign, then 2 to the power 10. The values are doubles, so `%f` prints them.''',
    r'''return 0;''':
        r'''End `main` and report 0 to the system, which means "finished without error".''',
    r'''printf("%.0f %.0f %.0f %.0f\n", ceil(3.0), floor(3.0), ceil(2.1), floor(-2.5));''':
        r'''Print four rounded values. `ceil` rounds up and `floor` rounds down, but a whole number stays as it is. So `ceil(3.0)` is 3, not 4. `floor(-2.5)` is -3, the next whole number down. `%.0f` prints a double with no digits after the point.''',

    # Added 2026-12-25 with the lesson’s last part
    r'''// input: 340''':
        r'''A comment, not code. It shows what the user types when the program runs.''',
    r'''int total, fee;''':
        r'''Make two `int` variables. `total` comes from the user. `fee` is set by exactly one of the three branches below.''',
    r'''scanf("%d", &total);''':
        r'''Read a whole number into `total`. This is the slanted box "read total".''',
    r'''if (total >= 500)''':
        r'''The first diamond. If the total is 500 or more, take the T arrow.''',
    r'''fee = 0;''':
        r'''The box on that T arrow. The other branches are skipped after it.''',
    r'''else if (total >= 200)''':
        r'''The second diamond. It sits on the F arrow of the first, so here the total is already known to be under 500.''',
    r'''fee = 20;''':
        r'''The box on the T arrow of the second diamond.''',
    r'''fee = 50;''':
        r'''The box at the end of both F arrows: the total is under 200.''',
    r'''printf("fee %d\n", fee);''':
        r'''All three paths meet here, at the slanted box "print fee". The line is outside the ladder, so it always runs.''',
    r'''int x = 12, y = 3, r = 0;''':
        r'''Set the inputs, and give `r` its starting value. `r` keeps this 0 if no box changes it.''',
    r'''if (x > 10) {''':
        r'''The first diamond. 12 > 10 is true. The `{` opens a body that holds the second diamond.''',
    r'''if (y > 5)''':
        r'''The second diamond. 3 > 5 is false, and its F arrow has no box, so nothing happens here.''',
    r'''r = 1;''':
        r'''The box on the T arrow of the second diamond. It does not run this time.''',
    r'''r = 2;''':
        r'''The box on the F arrow of the first diamond. The `}` before `else` ties it to `x > 10`, so it does not run either.''',
    r'''printf("r = %d\n", r);''':
        r'''Print `r`. No box ran, so it is still 0.''',
}
