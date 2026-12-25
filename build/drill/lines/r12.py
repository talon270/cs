"""
LINES · C DRILL · ROUND 12 (structures)
One plain-English reading for every code line the round 12 lesson shows, keyed by
the stripped line as readings.cell_lines returns it (PLAN-teach-everything.md, A1).

  · LINES   stripped code line -> reading; build_drill.readings_html shows each
            under the code cell where the line first appears

A reading says why the line is there, not only what it does. A symbol is
explained the first time it appears in this lesson, and not again. The build
refuses a missing reading and a reading for a line the lesson no longer shows.
"""

from __future__ import annotations

LINES: dict[str, str] = {
    # Cell 1: defining a structure
    r"struct student {":
        r"Start the definition of a new type named `struct student`. A structure groups values of different types under one name. This line only describes the type: it reserves no memory yet.",
    r"char name[30];":
        r"A member called `name`: an array of 30 `char`, to hold text.",
    r"int roll_number;":
        r"A member called `roll_number`, a whole number.",
    r"int total_marks;":
        r"A member called `total_marks`, a whole number. Members may have different types. That is the reason to use a structure rather than an array.",
    r"char dob[11];":
        r"A member called `dob`, an array of 11 `char`. Ten characters of date, and the `\0`, fit exactly.",
    r"};                         /* the semicolon is required */":
        r"End the definition. The `;` after the closing brace is required. Leave it out and the compiler reports an error on the line that follows.",

    # Cell 2: declaring variables
    r"struct student s1, s2, s3;":
        r"Make three variables of the type. Now memory is reserved: each variable holds its own `name`, `roll_number`, `total_marks` and `dob`. You write `struct student` every time, since `student` alone is only the tag.",

    # Cell 3: initialising
    r"struct student { int roll; char name[20]; float marks; };":
        r"Define a smaller type on one line. It has a whole number, a text array and a `float`, a number with a decimal part.",
    r'struct student s1 = {1, "Kar", 90.5f};':
        r"Make `s1` and fill its members in the order of the definition. `1` goes in `roll`, the text in `name`, and `90.5f` in `marks`. The `f` marks a `float` value.",
    r"struct student s2 = {.marks = 72.0f, .roll = 2};     /* designated: by name, any order */":
        r"Fill members by name. `.marks =` names the member to set, so the order does not matter. A member you leave out, here `name`, is set to zero, which gives an empty string.",
    r'printf("%d %s %.1f | %d [%s] %.1f\n", s1.roll, s1.name, s1.marks, s2.roll, s2.name, s2.marks);':
        r"Print the members of both variables. `s1.roll` uses the dot to pick one member out of `s1`. The brackets round `%s` show that `s2.name` is empty.",

    # Cell 4: the deck's mistake
    r"// warns: -Woverflow, -Wmultichar, -Wmissing-braces":
        r"A comment, not code. It lists the compiler warnings that this cell triggers. They all point at the mistake in the next lines.",
    r"struct student s2 = {2, 'Jenny', 80.42};":
        r"This line is the mistake. Single quotes make a character constant, not a string. `'Jenny'` becomes one `int` whose value the compiler picks. The braces fill `name` slot by slot. That `int` lands in `name[0]` as one byte, and 80.42 becomes 80 in `name[1]`. `marks` gets 0. A string takes double quotes.",
    r'printf("roll=%d name=[%s] marks=%.2f\n", s2.roll, s2.name, s2.marks);':
        r"Print the three members to show the damage. The `name` holds junk, not `Jenny`.",

    # Cell 5: members and scanf
    r"// input: Rahul 101":
        r"A comment, not code. It shows what the user types when the program runs.",
    r"struct student { char name[20]; int roll; } s1;":
        r"Define the type and make the variable `s1` in one statement. The name after the closing brace is the variable.",
    r'scanf("%19s %d", s1.name, &s1.roll);       /* name is an array: no & */':
        r"Read a word and a whole number from the keyboard. `s1.name` is an array, so its name already is an address, and no `&` is needed. `&s1.roll` is the address of the `roll` member, which `scanf` needs in order to fill it. The `19` keeps the word inside the array.",
    r"s1.roll += 5;":
        r"Add 5 to the member. A member such as `s1.roll` is an ordinary `int`: you may read it, add to it or take its address.",
    r'printf("Name: %s, roll: %d, third letter: %c\n", s1.name, s1.roll, s1.name[2]);':
        r"Print the members. `s1.name[2]` is the third character of the name: the dot picks the member, and `[2]` picks an item inside it.",

    # Cell 6: assignment copies
    r"struct marks { char who[8]; int m[3]; };":
        r"Define a type that holds two arrays. A structure may contain arrays.",
    r'struct marks a = {"Ana", {70, 80, 90}}, b;':
        r"Make `a` with values, and `b` with none. The inner braces fill the array `m`.",
    r"b = a;":
        r"Copy every member of `a` into `b`, arrays included. Plain arrays cannot be assigned like this, but structures can. Afterwards `b` is a separate copy.",
    r"b.m[0] = 0;":
        r"Change one item of `b`'s array. Because `b` is a copy, `a` does not change.",
    r"b.who[0] = 'E';":
        r"Change the first letter of `b`'s name. `a.who` keeps its letter, for the same reason.",
    r'printf("%s %d | %s %d\n", a.who, a.m[0], b.who, b.m[0]);':
        r"Print the name and the first mark of both. The two sides differ, which proves the copy was independent.",

    # Cell 7: typedef
    r"typedef struct {":
        r"Start a definition that has no tag, and give it a new name at the end. `typedef` makes a second name for a type.",
    r"int num, den;":
        r"Two members of the same type in one line: a numerator and a denominator.",
    r"} Frac;":
        r"End the definition. `Frac` is now the type name. After this you write `Frac` where you would write `struct ...`.",
    r"Frac half = {1, 2};":
        r"Make a `Frac` called `half` with `num` 1 and `den` 2.",
    r"Frac f = half;":
        r"Make `f` as a copy of `half`. This copies every member.",
    r"f.num = 3;":
        r"Change `num` in the copy. `half` does not change.",
    r'printf("%d/%d %d/%d\n", half.num, half.den, f.num, f.den);':
        r"Print both fractions. The slash between the `%d` codes is ordinary text.",

    # Cell 8: an array of structures
    r"struct st { int roll; float marks; };":
        r"Define a small type: a roll number and a mark.",
    r"struct st s[4] = {{1, 72.5f}, {2, 88.0f}, {3, 64.5f}, {4, 88.0f}};":
        r"Make an array of 4 structures, a table with one row per student. Each inner pair of braces fills one row.",
    r"int best = 0;":
        r"Keep the position of the best row seen so far. It starts at row 0.",
    r"float total = 0;":
        r"Start a running total of marks. It is a `float`, since the marks have decimal parts.",
    r"for (int i = 0; i < 4; i++) {":
        r"Visit each row. `i` is the row number.",
    r"total += s[i].marks;":
        r"Add this row's marks to the total. `s[i]` picks row `i`. `.marks` picks the member in it.",
    r"if (s[i].marks > s[best].marks)":
        r"Test whether this row beats the best so far. The test uses `>`, so on a tie the first row stays the best.",
    r"best = i;":
        r"Remember this row as the new best. Only the row number is stored.",
    r'printf("top roll %d with %.1f, average %.2f\n", s[best].roll, s[best].marks, total / 4);':
        r"Print the roll and the marks of the best row, then the average. The average is the total divided by the 4 rows.",

    # Cell 9: sorting structures
    r"struct st s[4] = {{1, 72.5f}, {2, 88.0f}, {3, 64.5f}, {4, 91.0f}};":
        r"Make a table of 4 rows to sort.",
    r"for (int i = 0; i < 3; i++)":
        r"Run the passes of a bubble sort. 4 rows need at most 3 passes.",
    r"for (int j = 0; j < 3 - i; j++)":
        r"Compare each neighbouring pair. The range shrinks by `i` each pass, because the last `i` rows are already placed.",
    r"if (s[j].marks < s[j + 1].marks) {      /* highest first */":
        r"Compare the marks, not the whole row. If the left row has fewer marks, the pair is out of order for a list that has the highest first.",
    r"struct st t = s[j];":
        r"Save the whole left row in a spare structure `t`. One assignment copies every member.",
    r"s[j] = s[j + 1];":
        r"Copy the whole right row over the left one.",
    r"s[j + 1] = t;":
        r"Put the saved row on the right. The swap took three assignments, because assignment moves a whole structure.",
    r"for (int i = 0; i < 4; i++)":
        r"Visit each row in its new order.",
    r'printf("%d ", s[i].roll);':
        r"Print the roll number of the row, and a space. The rolls show the new order.",
    r'printf("\n");':
        r"End the line once, after the loop.",

    # Cell 10: nested structures
    r"struct date { int d, m, y; };":
        r"Define a type for a date: day, month and year.",
    r"struct person { char name[10]; struct date dob; int marks[3]; };":
        r"Define a type that holds a text, a whole `struct date`, and an array of 3 marks. A member may itself be a structure.",
    r'struct person p = {"Ana", {24, 9, 2003}, {81, 77, 90}};':
        r"Make `p` and fill it. Each member has its own braces when it is a structure or an array: the first for `dob`, the second for `marks`.",
    r'printf("%s %02d/%02d/%d, subject 3: %d\n", p.name, p.dob.d, p.dob.m, p.dob.y, p.marks[2]);':
        r"Print the members. Dots chain: `p.dob.d` is the `d` member of the `dob` member. `%02d` pads a number with zeros to 2 digits. `p.marks[2]` is the third mark.",

    # Cell 11: passing and returning a structure
    r"#include <stdio.h>":
        r"Copy in the standard header that declares `printf`. Without it, the compiler does not know `printf`.",
    r"struct point { double x, y; };":
        r"Define a type for a point: two decimal numbers, `x` and `y`.",
    r"struct point midpoint(struct point a, struct point b)":
        r"Start a function that takes two points and returns one. The return type is `struct point`. Both parameters are copies of the caller's points.",
    r"struct point m = {(a.x + b.x) / 2, (a.y + b.y) / 2};":
        r"Build the middle point. Each member is the average of the two matching members.",
    r"return m;":
        r"Return the whole structure by value. This is the plain way to hand back two numbers at once.",
    r"int main(void)":
        r"Start the program. `main` is where C begins running. `void` says it takes no arguments.",
    r"struct point p = {0, 0}, q = {4, 6};":
        r"Make two points in one line.",
    r"struct point m = midpoint(p, q);":
        r"Call the function and keep the returned point. The function got copies, so `p` and `q` are unchanged.",
    r'printf("(%.1f, %.1f)\n", m.x, m.y);':
        r"Print the two members of the result. The brackets and the comma are ordinary text.",
    r"return 0;":
        r"End `main` and report success. 0 means no error.",

    # Cell 12: pointers to structures
    r"struct person { char name[10]; int age; };":
        r"Define a type with a name and an age.",
    r"void older(struct person p)      { p.age++; }      /* a copy */":
        r"A function that takes a structure by value. `p` is a copy, so `p.age++` adds 1 to the copy only. The caller sees no change. `++` means 'add 1'.",
    r"void older_ptr(struct person *p) { p->age++; }     /* the caller's struct */":
        r"A function that takes a pointer to a structure. `*` in the parameter means `p` holds the address of a `struct person`. `p->age` means 'follow the pointer, then take the member `age`'. So this adds 1 to the caller's own structure.",
    r'struct person a = {"Ravi", 20};':
        r"Make a person with the name Ravi and age 20.",
    r"older(a);":
        r"Call the by-value version. It changes a copy and the change is lost.",
    r"older_ptr(&a);":
        r"Call the pointer version. `&a` is the address of `a`, so the function changes `a` itself. This line runs twice, so the age goes up by 2.",
    r'printf("%s %d\n", a.name, a.age);':
        r"Print the name and the age. The age shows how many calls changed the real structure.",

    # Cell 13: padding
    r"struct A { char a; double b; char c; };":
        r"Define a type with a small member, a large member, then a small member.",
    r"struct B { double b; char a; char c; };":
        r"Define a type with the same three members in a different order. The data is the same, so only the order differs.",
    r'printf("%zu %zu\n", sizeof(struct A), sizeof(struct B));':
        r"Print the size of both types in bytes. `%zu` is the print code for a size. The two sizes differ because the compiler adds padding bytes to line up each member.",

    # Cell 14: union
    r"union U { int i; unsigned char c[4]; } u;":
        r"Define a union and make the variable `u`. A union looks like a structure, but all its members share the same memory. Here an `int` and four bytes sit on the same four bytes.",
    r"u.i = 0x41424344;":
        r"Store a number through the `int` member. `0x` starts a number written in base 16. Each pair of digits is one byte, and each of these bytes is also the code of a letter.",
    r'printf("%zu %c %c\n", sizeof u, u.c[0], u.c[3]);':
        r"Print the union's size, then two bytes read through the other member. `%c` prints a byte as a character. The same memory is read in a new way.",
}
