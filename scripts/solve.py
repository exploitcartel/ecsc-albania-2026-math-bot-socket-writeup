"""Math bot for Stromnetz Balance. usage: solve.py <host> <port>
The expression is parsed with ast and only + - * and brackets are allowed, so nothing the server sends is ever executed."""
import ast, operator, re, socket, sys
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul}
def calc(n):
    if isinstance(n, ast.Expression): return calc(n.body)
    if isinstance(n, ast.Constant) and isinstance(n.value, int): return n.value
    if isinstance(n, ast.BinOp) and type(n.op) in OPS: return OPS[type(n.op)](calc(n.left), calc(n.right))
    raise ValueError('unexpected expression')
s = socket.create_connection((sys.argv[1], int(sys.argv[2])), timeout=10); buf = b''
while True:
    chunk = s.recv(4096)
    if not chunk: break
    buf += chunk
    while b'= ?\n' in buf:
        line, _, buf = buf.partition(b'= ?\n'); text = line.decode(errors='replace')
        m = re.search(r'Round (\d+)/(\d+): (.+) ', text + ' ')
        if not m: continue
        ans = calc(ast.parse(m.group(3).strip(), mode='eval'))
        if int(m.group(1)) >= 99: print(f'Round {m.group(1)}/{m.group(2)}: {m.group(3).strip()} = ?\nAnswer: {ans}')
        s.sendall(f'{ans}\n'.encode())
print(buf.decode(errors='replace'), end='')
