<div align="center">

<img src="assets/banner.svg" alt="Stromnetz Balance: power pylons, a sparking line and a sine wave, animated" width="100%">

<br>

![Event](https://img.shields.io/badge/ECSC%20ALBANIA-2026-ffd23f?style=for-the-badge&labelColor=07111f)
![Category](https://img.shields.io/badge/CATEGORY-MISC-38e1ff?style=for-the-badge&labelColor=07111f)
![Points](https://img.shields.io/badge/POINTS-100-6bff9e?style=for-the-badge&labelColor=07111f)
![Technique](https://img.shields.io/badge/TECHNIQUE-SOCKET%20MATH%20BOT-ff5470?style=for-the-badge&labelColor=07111f)

**A terminal asks for 100 sums in a row and gives a human no time. A short script answers them all, and the server hands over the token.**

</div>

---

## 🏁 Result

| | |
|---|---|
| **Challenge** | Stromnetz Balance |
| **Event** | ECSC Albania 2026, Internal Selection (Operation Ruhr-of-Engagement) |
| **Category** | Misc |
| **Points** | 100 |
| **Flag** | `ECSC_AL{3851ad2661494013bcf7013a30ac18be}` |

## 📑 Contents

1. [Description](#1--description)
2. [Analysis](#2--analysis)
3. [Solution](#3--solution)
4. [The solver, line by line](#4--the-solver-line-by-line)
5. [Why not eval](#5--why-not-eval)
6. [Flag](#6--flag)
7. [How I checked it](#7--how-i-checked-it)
8. [Notes and limits](#-notes-and-limits)

---

## 1. 📜 Description

> The Ruhr power grid load balancing terminal has an unusual scripting interface. Interact with it to retrieve the flag.

The challenge gives `nc` access to a server that simulates an industrial grid terminal of the Ruhr region.

---

## 2. 🔍 Analysis

Connecting with `nc ctf.ecsc.al 28049` prints a banner and immediately asks for an arithmetic result. If the answer does not arrive in time, the server closes the session:

```bash
nc ctf.ecsc.al 28049
```

![The banner, round 1 and the timeout message](images/01_connect.png)

What the screenshot shows:

| Line | Meaning |
|---|---|
| the box with the operations center name | the banner, only decoration |
| `CRITICAL ALERT: Ruhr industrial load imbalance detected!` | the story of the challenge |
| `Round 1/100: (431 * 254) + 414 - 676 = ?` | the first question: the format is `Round N/100: <expression> = ?` |
| `[TIMEOUT] Response too slow - grid overloaded!` | the server gave up, because nobody answered in time |

The server asks for **100 equations in a row**, each with a very short timeout, so it cannot be done by hand. The expression always has the form `(a * b) + c - d`: whole numbers, the operators `+`, `-` and `*`, and one pair of brackets.

<div align="center">
<img src="assets/hundred-rounds.svg" alt="Two lanes of 100 cells: the script passes all rounds, a human fails round 1; and the shape of a round" width="100%">
</div>

---

## 3. 🛠️ Solution

A classic "math bot". The script reads the line, calculates the result and sends it back before the timeout.

I used a plain socket with `ast` instead of `eval()`, so only the operators `+`, `-` and `*` are accepted and nothing from the server is ever executed.

```bash
python3 solve.py ctf.ecsc.al 28049
```

With pwntools the same logic is:

```python
from pwn import *
import re
conn = remote('ctf.ecsc.al', 28049)
for i in range(100):
    data = conn.recvuntil(b'= ?').decode()
    expr = re.search(r'Round \d+/\d+: (.+) = \?', data).group(1).strip()
    conn.sendline(str(eval(expr)).encode())
print(conn.recvall().decode())
```

> [!WARNING]
> The pwntools version uses `eval()` only because it is the shortest way to show the idea. The text comes from the server, so for real use prefer the `ast` version in `scripts/solve.py` ([why](#5--why-not-eval)).

All 100 rounds are answered and the server prints the token:

![The last two rounds, the success message and the token](images/02_solve.png)

The solver prints only rounds 99 and 100 with their answers, so the screenshot stays short, but it answers every round.

| Round | Expression | Working | Answer |
|---:|---|---|---:|
| 99 | `(505 * 574) + 421 - 771` | 289870 + 421 = 290291, minus 771 | **289520** |
| 100 | `(186 * 842) + 172 - 184` | 156612 + 172 = 156784, minus 184 | **156600** |

---

## 4. 🔬 The solver, line by line

The full script is `scripts/solve.py`. These are its parts:

| Part | What it does |
|---|---|
| `OPS = {ast.Add: ..., ast.Sub: ..., ast.Mult: ...}` | the allow-list: only these three operations exist for the solver |
| `calc(n)` | walks the syntax tree: a number returns itself, a `BinOp` with an allowed operator calls itself on the left and right side, anything else raises `ValueError` |
| `socket.create_connection(..., timeout=10)` | the plain TCP connection, like `nc`; no library is needed |
| `buf += chunk` and `buf.partition(b'= ?\n')` | collects the bytes and cuts out one question at a time, so it works even if TCP delivers half a line |
| `re.search(r'Round (\d+)/(\d+): (.+) ', ...)` | takes the round numbers and the expression from the line |
| `ast.parse(expr, mode='eval')` | turns the text into a tree without running it |
| `s.sendall(f'{ans}\n'.encode())` | sends the answer immediately, which is what beats the timeout |
| the last `print(buf.decode(...))` | prints the closing message with the token |

The whole loop needs no sleep and no thinking time, so 100 rounds take a fraction of a second.

---

## 5. 🛡️ Why not eval

<div align="center">
<img src="assets/safe-parser.svg" alt="The ast allow-list route against the eval shortcut" width="100%">
</div>

`eval()` runs whatever string it gets. The expression comes from the server, and a challenge server is not trusted, so a hostile line such as `__import__('os').system(...)` would run on your own machine. The `ast` route gives the same answers for these questions and rejects everything that is not a number or `+`, `-`, `*`.

> [!TIP]
> The same habit applies outside CTFs: data from the network is data. Parse it with a strict grammar and never hand it to an interpreter.

---

## 6. 🚩 Flag

```
ECSC_AL{3851ad2661494013bcf7013a30ac18be}
```

---

## 7. ✔️ How I checked it

I ran the scripts again while writing this document, on my own machine against the local server `scripts/mock_server.py` (see the notes):

```bash
python3 mock_server.py 28049 &
python3 solve.py 127.0.0.1 28049
```

Output:

```
Round 99/100: (505 * 574) + 421 - 771 = ?
Answer: 289520
Round 100/100: (186 * 842) + 172 - 184 = ?
Answer: 156600
[OK] Grid segment balanced.
[SUCCESS] All grid sectors balanced!
Steag Grid AI: Stability restored. Authorization token:
ECSC_AL{3851ad2661494013bcf7013a30ac18be}
```

This is the same text as in image 02, and the run took about **0.3 seconds** for 100 rounds. I checked the arithmetic of the two printed rounds by hand: `505 * 574 = 289870`, `+ 421 = 290291`, `- 771 = 289520`, and `186 * 842 = 156612`, `+ 172 = 156784`, `- 184 = 156600`.

For the other side I opened a connection and waited 2.2 seconds without answering. The server replied:

```
Round 1/100: (431 * 254) + 414 - 676 = ?
[TIMEOUT] Response too slow - grid overloaded!
```

That is image 01. The timeout here is 1.5 seconds, which is my choice for the local copy.

---

## 📝 Notes and limits

- **The images are not captures from the competition.** They were made against a small local server (`scripts/mock_server.py`) that I wrote from the notes: same banner, same round format, 100 rounds, short timeout. The numbers in the equations are random and differ from the real ones. The flag printed at the end is the one from the notes, so a run against my copy does not prove it. The host name in the command line is the original one for readability, but the run is local. The Kali terminal look is a template.
- The real timeout of the competition server is not in my notes. 1.5 seconds is the value of the local copy.
- The pwntools snippet is shown as in my notes. It uses `eval()`, see the warning above. The script I actually ran is `scripts/solve.py` with `ast`.
- `make_shots.py`, the script that draws the images, is not included, because it only renders pictures and holds paths of my machine.
- All images are included unchanged.

**Scripts:** `mock_server.py`, `solve.py`, plus `assets/make_assets.py` (the graphics) added here.

---

<div align="center">

<sub>exploitcartel ⚡ the server sends text, the solver sends answers, and nothing runs in between</sub>

</div>
