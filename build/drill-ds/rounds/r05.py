"""
ROUND 05 · DS DRILL · stacks and queues (CSD102 Lec 8)
  · a stack on an array (top = -1 is empty) and on a linked list; overflow and underflow
  · using one: reversing, matching brackets
  · postfix: evaluating it, and converting infix to it with a stack of operators
  · a queue: linear array (false overflow), circular array (modular arithmetic), linked
  · which structure to pick

Written fresh on the lecture's ideas and the exam's question shapes, never copied
from either (PLAN-ds-drill.md A3). Programs here use `top`, `front` and `rear`, the
words the exam uses, and give everything else its own names. A runtime-error card
dies on a null pointer, because only a null write or read stops a plain build.
Every answer is run under gcc and clang by build/drill_ds.py.
"""

from __future__ import annotations


def _ln(code: str, needle: str) -> int:
    """The 1-based line of the first line that holds needle."""
    for n, line in enumerate(code.split("\n"), 1):
        if needle in line:
            return n
    raise ValueError(f"no line holds {needle!r}")


# ---- shared code ---------------------------------------------------------

# The circular array queue the lecture teaches: front = rear = -1 is empty, the
# last removal resets both, and the full test is (rear + 1) % MAX == front.
CQ = """#include <stdio.h>
enum { MAX = 5, NONE = -1 };

int slots[MAX];
int front = NONE;
int rear = NONE;

int enqueue(int v) {
    int nxt = (1 + rear) % MAX;
    if (nxt == front)
        return 0;
    front = front < 0 ? 0 : front;
    rear = nxt;
    slots[rear] = v;
    return 1;
}

int dequeue(void) {
    int got = slots[front];
    int last = front == rear;
    if (last) {
        rear = NONE;
        front = rear;
    } else {
        int ahead = (1 + front) % MAX;
        front = ahead;
    }
    return got;
}
"""

STACK_STATE = """int box[5];
int top = -1;
box[++top] = 4;
box[++top] = 9;
int first = box[top--];
box[++top] = 6;
box[++top] = 2;
int second = box[top--];
(void)first;
(void)second;
"""

# ---- whole programs -------------------------------------------------------

TO_POSTFIX = """#include <stdio.h>

static int rank(char op) {
    return op == '*' || op == '/' ? 2 : 1;
}

int main(void) {
    const char *infix = "a+b*(c-d)";
    char hold[16];
    int top = -1;
    for (const char *ch = infix; *ch != '\\0'; ch++) {
        if (*ch >= 'a' && *ch <= 'z') {
            putchar(*ch);
        } else if (*ch == '(') {
            hold[++top] = *ch;
        } else if (*ch == ')') {
            while (hold[top] != '(')
                putchar(hold[top--]);
            top--;
        } else {
            while (top >= 0 && hold[top] != '(' && rank(hold[top]) >= rank(*ch))
                putchar(hold[top--]);
            hold[++top] = *ch;
        }
    }
    while (top >= 0)
        putchar(hold[top--]);
    putchar('\\n');
    return 0;
}"""

CQ_TRACE = CQ + """
int main(void) {
    for (int v = 3; v <= 12; v += 3)
        enqueue(v);
    int one = dequeue();
    int two = dequeue();
    printf("%d %d\\n", one, two);
    int r1 = enqueue(15);
    int r2 = enqueue(18);
    int r3 = enqueue(21);
    int r4 = enqueue(24);
    printf("%d %d %d %d\\n", r1, r2, r3, r4);
    int three = dequeue();
    printf("%d front=%d rear=%d\\n", three, front, rear);
    return 0;
}"""

PUSH_VALUE = """#include <stdio.h>

struct pile {
    int slot[4];
    int top;
};

void push(struct pile p, int v) {
    p.slot[++p.top] = v;
}

int main(void) {
    struct pile s = {.top = -1};
    int val = 5;
    push(&s, val);
    printf("%d\\n", s.slot[0]);
    return 0;
}"""

POP_EMPTY = """#include <stdio.h>
#include <stdlib.h>

struct link {
    char ch;
    struct link *below;
};

struct link *top = NULL;

void push(char c) {
    struct link *nd = malloc(sizeof *nd);
    nd->ch = c;
    nd->below = top;
    top = nd;
}

char pop(void) {
    char c = top->ch;
    struct link *gone = top;
    top = top->below;
    free(gone);
    return c;
}

int balanced(const char *e) {
    for (; *e != '\\0'; e++) {
        if (*e == '(')
            push('(');
        else if (*e == ')' && pop() != '(')
            return 0;
    }
    return top == NULL;
}

int main(void) {
    puts("checking (())");
    printf("%d\\n", balanced("(())"));
    puts("checking ())");
    printf("%d\\n", balanced("())"));
    return 0;
}"""

DEQ_EMPTY = """#include <stdio.h>
#include <stdlib.h>

struct node {
    int val;
    struct node *next;
};

struct node *front = NULL;
struct node *rear = NULL;

void enqueue(int v) {
    struct node *nd = malloc(sizeof *nd);
    nd->val = v;
    nd->next = NULL;
    if (rear != NULL)
        rear->next = nd;
    else
        front = nd;
    rear = nd;
}

int dequeue(void) {
    int v = front->val;
    struct node *gone = front;
    struct node *after = gone->next;
    front = after;
    free(gone);
    if (!front)
        rear = NULL;
    return v;
}

int main(void) {
    enqueue(5);
    printf("served %d\\n", dequeue());
    printf("served %d\\n", dequeue());
    return 0;
}"""

PUSH_INDEX = """#include <stdio.h>

enum { LIMIT = 4 };

int slot[LIMIT];
int top = -1;

void push(int v) {
    slot[top++] = v;
}

int pop(void) {
    return slot[top--];
}

int main(void) {
    push(8);
    push(5);
    int a = pop();
    int b = pop();
    printf("%d %d\\n", a, b);
    return 0;
}"""

CQ_WRAP = """#include <stdio.h>
enum { MAX = 5, NONE = -1 };

int slots[MAX];
int front = NONE;
int rear = NONE;

int enqueue(int v) {
    int nxt = 1 + rear;
    if (nxt == front)
        return 0;
    front = front < 0 ? 0 : front;
    rear = nxt;
    slots[rear] = v;
    return 1;
}

int dequeue(void) {
    int got = slots[front];
    int last = front == rear;
    if (last) {
        rear = NONE;
        front = rear;
    } else {
        int ahead = (1 + front) % MAX;
        front = ahead;
    }
    return got;
}

int main(void) {
    for (int v = 11; v <= 44; v += 11)
        enqueue(v);
    dequeue();
    dequeue();
    dequeue();
    enqueue(55);
    enqueue(66);
    enqueue(77);
    while (front != NONE) {
        int got = dequeue();
        printf("%d ", got);
    }
    printf("\\n");
    return 0;
}"""

PREC_TIE = """#include <stdio.h>

static int rank(char op) {
    return op == '*' || op == '/' ? 2 : 1;
}

int main(void) {
    const char *infix = "p-q-r";
    char hold[16];
    int top = -1;
    for (const char *ch = infix; *ch != '\\0'; ch++) {
        if (*ch >= 'a' && *ch <= 'z') {
            putchar(*ch);
        } else {
            while (top >= 0 && rank(hold[top]) > rank(*ch))
                putchar(hold[top--]);
            hold[++top] = *ch;
        }
    }
    while (top >= 0)
        putchar(hold[top--]);
    putchar('\\n');
    return 0;
}"""

LQ_STALE = """#include <stdio.h>
#include <stdlib.h>

struct node {
    int val;
    struct node *next;
};

struct node *front = NULL;
struct node *rear = NULL;

void enqueue(int v) {
    struct node *nd = malloc(sizeof *nd);
    nd->val = v;
    nd->next = NULL;
    if (rear != NULL)
        rear->next = nd;
    else
        front = nd;
    rear = nd;
}

int dequeue(void) {
    int v = front->val;
    struct node *gone = front;
    struct node *after = gone->next;
    front = after;
    free(gone);
    return v;
}

int main(void) {
    enqueue(1);
    int v = dequeue();
    enqueue(2);
    printf("%d\\n", v);
    return 0;
}"""

STACK_ORDER = """#include <stdio.h>

static int can(const int *want) {
    int box[6];
    int top = -1;
    int next = 10;
    for (int lap = 0; lap < 5; lap++) {
        while ((top < 0 || box[top] != want[lap]) && next <= 50) {
            box[++top] = next;
            next += 10;
        }
        if (top < 0 || box[top] != want[lap])
            return 0;
        top--;
    }
    return 1;
}

int main(void) {
    int wa[] = {20, 40, 10, 50, 30}, wb[] = {10, 30, 20, 40, 50}, wc[] = {20, 30, 10, 50, 40}, wd[] = {10, 50, 40, 30, 20};
    printf("%d %d %d %d\\n", can(wa), can(wb), can(wc), can(wd));
    return 0;
}"""

POSTFIX_VAL = """const char *e = "942*-63/+";
int box[8];
int top = -1;
for (const char *ch = e; *ch != '\\0'; ch++) {
    if (*ch >= '0' && *ch <= '9') {
        box[++top] = *ch - '0';
    } else {
        int rhs = box[top--];
        int lhs = box[top--];
        box[++top] = *ch == '+' ? lhs + rhs : *ch == '-' ? lhs - rhs : *ch == '*' ? lhs * rhs : lhs / rhs;
    }
}
printf("%d\\n", box[top]);"""

LINEAR_LEFT = """int slots[6];
int front = -1;
int rear = -1;
int ok = 0;
for (int v = 1; v <= 5; v++) {
    if (rear == 5)
        continue;
    front = front < 0 ? 0 : front;
    slots[++rear] = v;
}
for (int lap = 0; lap < 3; lap++)
    front++;
for (int w = 0; w < 9; w++) {
    if (rear == 5)
        break;
    slots[++rear] = w;
    ok++;
}
(void)slots;
(void)front;
printf("%d\\n", ok);"""


ITEMS = [
    # ---- choose one, or choose all ------------------------------------
    dict(id="r05.postfix-val", see="r05.postfix", t="mcq",
         q="What does the postfix expression <code>942*-63/+</code> evaluate to? Every operand is one digit.",
         opts=["3", "1", "11", "-1"], a=0,
         proof=dict(code=POSTFIX_VAL, stdout="3")),
    dict(id="r05.linear-left", see="r05.queue", t="mcq",
         q="A linear array queue has <code>MAX = 6</code>. An enqueue writes at <code>rear + 1</code> and fails when <code>rear == MAX - 1</code>. "
           "A dequeue only moves <code>front</code> forward. Five enqueues and then three dequeues happen. How many more enqueues succeed?",
         opts=["1", "3", "4", "0"], a=0,
         proof=dict(code=LINEAR_LEFT, stdout="1")),
    dict(id="r05.cq-facts", see="r05.queue-circ", t="multi",
         q="A circular array queue has <code>MAX = 5</code> and starts empty with <code>front = rear = -1</code>. Enqueue is "
           "<code>rear = (rear + 1) % MAX</code>, and the queue is full when <code>(rear + 1) % MAX == front</code>. "
           "Which statements are true? Choose all that apply.",
         opts=["After four enqueues, `front` is 0 and `rear` is 3",
               "The queue is full whenever `rear == MAX - 1`",
               "The queue is full exactly when `(rear + 1) % MAX == front`",
               "With five items queued and one dequeued, an enqueue cannot wrap to slot 0",
               "`front` can be larger than `rear` while the queue holds items"],
         a=[0, 2, 4],
         proofs=[
             dict(code=CQ + "\nint main(void) {\n    for (int lap = 0; lap < 4; lap++)\n        enqueue(lap * 7);\n    printf(\"%d %d\\n\", front, rear);\n    return 0;\n}",
                  stdout="0 3"),
             dict(code=CQ + "\nint main(void) {\n    for (int lap = 0; lap < 5; lap++)\n        enqueue(lap * 7);\n    dequeue();\n    dequeue();\n    dequeue();\n    printf(\"%d\\n\", enqueue(9));\n    return 0;\n}",
                  stdout="1"),
             dict(code=CQ + "\nint main(void) {\n    for (int lap = 0; lap < 4; lap++)\n        enqueue(lap * 7);\n    int look = (1 + rear) % MAX;\n    int before = look == front;\n    enqueue(5);\n    look = (1 + rear) % MAX;\n    int after = look == front;\n    printf(\"%d %d\\n\", before, after);\n    return 0;\n}",
                  stdout="0 1"),
             dict(code=CQ + "\nint main(void) {\n    for (int lap = 0; lap < 5; lap++)\n        enqueue(lap * 7);\n    dequeue();\n    enqueue(9);\n    printf(\"%d\\n\", rear);\n    return 0;\n}",
                  stdout="0"),
             dict(code=CQ + "\nint main(void) {\n    for (int lap = 0; lap < 5; lap++)\n        enqueue(lap * 7);\n    dequeue();\n    dequeue();\n    dequeue();\n    enqueue(8);\n    enqueue(9);\n    printf(\"%d %d\\n\", front, rear);\n    return 0;\n}",
                  stdout="3 1"),
         ]),
    dict(id="r05.stack-state", see="r05.stack", t="multi",
         q="An array stack <code>box</code> holds five ints; <code>top</code> is -1 when empty, <code>push</code> is <code>box[++top] = v</code> "
           "and <code>pop</code> is <code>box[top--]</code>. After the code below runs, which statements are true? Choose all that apply.",
         code="box[++top] = 4;\nbox[++top] = 9;\nint first = box[top--];\nbox[++top] = 6;\nbox[++top] = 2;\nint second = box[top--];",
         opts=["`top` is 2",
               "`box[1]` holds 9",
               "`box[2]` still holds 2",
               "`first` is 2 and `second` is 9",
               "The stack holds four values"],
         a=[2],
         proofs=[
             dict(code=STACK_STATE + r'printf("%d\n", top);', stdout="1"),
             dict(code=STACK_STATE + r'printf("%d\n", box[1]);', stdout="6"),
             dict(code=STACK_STATE + r'printf("%d\n", box[2]);', stdout="2"),
             dict(code=STACK_STATE + r'printf("%d %d\n", first, second);', stdout="9 2"),
             dict(code=STACK_STATE + r'printf("%d\n", top + 1);', stdout="2"),
         ]),
    dict(id="r05.stack-order", see="r05.stack", t="mcq",
         q="The numbers 10, 20, 30, 40, 50 are pushed onto an empty stack in that order, and pops may happen between any two pushes. "
           "Which pop order is impossible?",
         opts=["20 40 10 50 30", "10 30 20 40 50", "20 30 10 50 40", "10 50 40 30 20"], a=0,
         proof=dict(code=STACK_ORDER, stdout="0 1 1 1")),
    dict(id="r05.lq-last", see="r05.queue-linked", t="mcq",
         q="A linked queue keeps <code>front</code> and <code>rear</code>, and an enqueue tests <code>rear == NULL</code> to see an empty queue. "
           "A dequeue removes the only node and frees it. What else must it do?",
         opts=["Set `rear` to `NULL` as well as `front`",
               "Nothing: `rear` is not read when `front` is `NULL`",
               "Set `front` to `rear`",
               "Free `rear` a second time"], a=0,
         proof=dict(code=LQ_STALE, ub="heap-use-after-free")),

    # ---- what does it print, or what goes wrong ----------------------------
    dict(id="r05.to-postfix", see="r05.postfix", t="out", code=TO_POSTFIX, a="abcd-*+\n"),
    dict(id="r05.cq-trace", see="r05.queue-circ", t="out", code=CQ_TRACE, a="3 6\n1 1 1 0\n9 front=3 rear=1\n"),
    dict(id="r05.push-value", see="r05.stack", t="out", code=PUSH_VALUE, a="", fails="compile", line=_ln(PUSH_VALUE, "push(&s, val)")),
    dict(id="r05.pop-empty", see="r05.stack-linked", t="out", code=POP_EMPTY, a="checking (())\n1\nchecking ())\n", fails="runtime",
         line=_ln(POP_EMPTY, "char c = top->ch;")),
    dict(id="r05.deq-empty", see="r05.queue-linked", t="out", code=DEQ_EMPTY, a="served 5\n", fails="runtime",
         line=_ln(DEQ_EMPTY, "int v = front->val;")),

    # ---- one line is wrong ------------------------------------------------
    dict(id="r05.push-index", see="r05.stack", t="fixline", 
         q="<code>push</code> puts a value on the stack and <code>pop</code> takes the newest one off. The program should print <code>5 8</code>. One line is wrong.",
         code=PUSH_INDEX,
         bad=_ln(PUSH_INDEX, "slot[top++] = v;"), fix="slot[++top] = v;", alt=[],
         expect="5 8", broken=dict(ub="out of bounds")),
    dict(id="r05.cq-wrap", see="r05.queue-circ", t="fixline", 
         q="This is a circular queue with 5 slots. The program should print <code>44 55 66 77</code>. One line is wrong.",
         code=CQ_WRAP,
         bad=_ln(CQ_WRAP, "int nxt = 1 + rear;"), fix="int nxt = (1 + rear) % MAX;", alt=[],
         expect="44 55 66 77", broken=dict(ub="out of bounds")),
    dict(id="r05.prec-tie", see="r05.postfix", t="fixline", 
         q="The program turns the infix expression <code>p-q-r</code> into postfix. It should print <code>pq-r-</code>. One line is wrong.",
         code=PREC_TIE,
         bad=_ln(PREC_TIE, "rank(hold[top]) > rank(*ch)"), fix="while (top >= 0 && rank(hold[top]) >= rank(*ch))", alt=[],
         expect="pq-r-", broken=dict(stdout="pqr--")),

    # ---- write the code ---------------------------------------------------
    dict(id="r05.reverse", see="r05.stack-use", t="code",
         q="Write the body of <code>reverse</code>. It reverses the string <code>s</code> in place, using an array stack of at most 32 characters: "
           "push every character, then pop them back into <code>s</code>.",
         a="char hold[32];\nint top = -1;\nfor (int idx = 0; s[idx] != '\\0'; idx++)\n    hold[++top] = s[idx];\nfor (int idx = 0; top >= 0; idx++)\n    s[idx] = hold[top--];",
         test=r"""#include <stdio.h>

void reverse(char *s) {
    {a}
}

int main(void) {
    char w1[] = "stack", w2[] = "x", w3[] = "", w4[] = "ab cd";
    reverse(w1);
    reverse(w2);
    reverse(w3);
    reverse(w4);
    printf("%s|%s|%s|%s\n", w1, w2, w3, w4);
    return 0;
}
""", expect="kcats|x||dc ba"),
    dict(id="r05.balanced", see="r05.stack-use", t="code",
         q="Write the body of <code>balanced</code>. It returns 1 when every <code>(</code>, <code>[</code> and <code>{</code> in <code>e</code> is closed by its own kind in the right order, "
           "and 0 otherwise. Other characters are ignored. Use an array stack of at most 32 characters.",
         a="char hold[32];\nint top = -1;\nfor (; *e != '\\0'; e++) {\n    if (*e == '(' || *e == '[' || *e == '{') {\n        hold[++top] = *e;\n    } else if (*e == ')' || *e == ']' || *e == '}') {\n"
           "        if (top < 0)\n            return 0;\n        char open = hold[top--];\n        if ((*e == ')' && open != '(') || (*e == ']' && open != '[') || (*e == '}' && open != '{'))\n            return 0;\n    }\n}\nreturn top == -1;",
         test=r"""#include <stdio.h>

int balanced(const char *e) {
    {a}
}

int main(void) {
    printf("%d%d%d%d%d%d%d\n", balanced("([x]{y})"), balanced("(]"), balanced("(("), balanced(")"), balanced(""), balanced("{(a)[b]}"), balanced("[(])"));
    return 0;
}
""", expect="1000110"),
    dict(id="r05.eval", see="r05.postfix", t="code",
         q="Write the body of <code>eval</code>. It evaluates a postfix expression of single-digit operands and the operators <code>+ - * /</code>, "
           "with no spaces, and returns the result as an <code>int</code>. The operand pushed second is the right-hand side.",
         a="int box[16];\nint top = -1;\nfor (; *e != '\\0'; e++) {\n    if (*e >= '0' && *e <= '9') {\n        box[++top] = *e - '0';\n    } else {\n        int rhs = box[top--];\n        int lhs = box[top--];\n"
           "        int r = 0;\n        if (*e == '+')\n            r = lhs + rhs;\n        else if (*e == '-')\n            r = lhs - rhs;\n        else if (*e == '*')\n            r = lhs * rhs;\n        else\n            r = lhs / rhs;\n        box[++top] = r;\n    }\n}\nreturn box[top];",
         test=r"""#include <stdio.h>

int eval(const char *e) {
    {a}
}

int main(void) {
    printf("%d %d %d %d %d\n", eval("62+3*"), eval("93-4/"), eval("82/3-"), eval("7"), eval("51-2-"));
    return 0;
}
""", expect="24 1 1 7 2"),
    dict(id="r05.enqueue", see="r05.queue-circ", t="code",
         q="Write the body of <code>enqueue</code> for a circular array queue of <code>MAX</code> slots with <code>front = rear = -1</code> when empty. "
           "It stores <code>v</code> and returns 1, or returns 0 without changing anything when the queue is full.",
         a="int nxt = (1 + rear) % MAX;\nif (nxt == front)\n    return 0;\nfront = front < 0 ? 0 : front;\nrear = nxt;\nslots[rear] = v;\nreturn 1;",
         test=r"""#include <stdio.h>
enum { MAX = 4, NONE = -1 };

int slots[MAX];
int front = NONE;
int rear = NONE;

int enqueue(int v) {
    {a}
}

int dequeue(void) {
    int got = slots[front];
    int last = front == rear;
    if (last) {
        rear = NONE;
        front = rear;
    } else {
        int ahead = (1 + front) % MAX;
        front = ahead;
    }
    return got;
}

int main(void) {
    int ok[6], n = 0;
    for (int v = 20; v <= 50; v += 10)
        ok[n++] = enqueue(v);
    ok[n++] = enqueue(60);
    int first = dequeue();
    ok[n++] = enqueue(70);
    for (int idx = 0; idx < n; idx++)
        printf("%d", ok[idx]);
    printf(" %d front=%d rear=%d\n", first, front, rear);
    return 0;
}
""", expect="111101 20 front=1 rear=0"),
]
