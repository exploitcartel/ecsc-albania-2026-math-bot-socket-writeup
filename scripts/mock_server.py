"""Local re-creation of the Stromnetz Balance terminal, written from my notes (NOT the real server).
usage: mock_server.py <port>"""
import socketserver, random, sys, time
FLAG = 'ECSC_AL{3851ad2661494013bcf7013a30ac18be}'
BANNER = ('╔══════════════════════════════════════════════════════════════════╗\n'
          '║      RUHR POWER GRID OPERATIONS CENTER (Steag/RWE)              ║\n'
          '║         Industrielles Lastausgleichssystem v4.2                  ║\n'
          '╚══════════════════════════════════════════════════════════════════╝\n'
          'CRITICAL ALERT: Ruhr industrial load imbalance detected!\n')
class H(socketserver.StreamRequestHandler):
    def handle(self):
        self.wfile.write(BANNER.encode()); rnd = random.Random(7)
        for i in range(1, 101):
            a, b, c, d = rnd.randrange(100, 1000), rnd.randrange(100, 1000), rnd.randrange(10, 1000), rnd.randrange(10, 1000)
            self.wfile.write(f'Round {i}/100: ({a} * {b}) + {c} - {d} = ?\n'.encode()); self.wfile.flush()
            self.connection.settimeout(1.5)
            try: ans = self.rfile.readline().strip()
            except Exception: ans = b''
            if ans != str(a * b + c - d).encode():
                self.wfile.write(b'[TIMEOUT] Response too slow - grid overloaded!\n'); return
            self.wfile.write(b'[OK] Grid segment balanced.\n')
        self.wfile.write(f'[SUCCESS] All grid sectors balanced!\nSteag Grid AI: Stability restored. Authorization token:\n{FLAG}\n'.encode())
class S(socketserver.ThreadingTCPServer): allow_reuse_address = True
S(('127.0.0.1', int(sys.argv[1])), H).serve_forever()
