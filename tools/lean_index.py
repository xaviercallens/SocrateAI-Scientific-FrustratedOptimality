"""Index plein texte (SQLite FTS5) des déclarations d'une arborescence Lean 4 (Mathlib, bibliothèques locales).

Construire : python3 -I lean_index.py build INDEX.sqlite ROOT [ROOT ...]
Chercher   : python3 -I lean_index.py search INDEX.sqlite "mots clés" [N]
Extraction approximative par expressions régulières (pas par le compilateur) : le nom est celui écrit dans
la source, préfixé par les `namespace` ouverts ; l'énoncé est le texte jusqu'à `:=`, `where` ou `|`.
Ce n'est pas un index sémantique ; une couche vectorielle (plongements) peut être ajoutée plus tard.
"""
import os, re, sqlite3, sys

DECL = re.compile(r'^\s*(?:@\[[^\]]*\]\s*)*(?:(?:private|protected|noncomputable|unsafe|partial)\s+)*'
                  r'(theorem|lemma|def|abbrev|instance|structure|class|inductive|axiom)\s+([^\s:({\[]+)?')
NS = re.compile(r'^\s*namespace\s+(\S+)')
END = re.compile(r'^\s*end\s+(\S+)')

def decls(path):
    ns, lines = [], open(path, encoding="utf-8", errors="replace").read().split("\n")
    i = 0
    while i < len(lines):
        ln = lines[i]
        m = NS.match(ln)
        if m: ns.append(m.group(1))
        m = END.match(ln)
        if m and ns and ns[-1] == m.group(1): ns.pop()
        m = DECL.match(ln)
        if m and m.group(2):
            buf = [ln]; j = i + 1
            while j < len(lines) and j < i + 12 and ":=" not in buf[-1] and "where" not in buf[-1] and not lines[j].lstrip().startswith("|"):
                buf.append(lines[j]); j += 1
            stmt = " ".join(x.strip() for x in buf)
            stmt = re.split(r":=|\bwhere\b", stmt)[0][:700]
            yield i + 1, m.group(1), ".".join(ns + [m.group(2)]), stmt
        i += 1

def build(db, roots):
    if os.path.exists(db): os.remove(db)
    con = sqlite3.connect(db)
    con.execute("CREATE VIRTUAL TABLE d USING fts5(name, stmt, kind UNINDEXED, file UNINDEXED, line UNINDEXED, tokenize='unicode61 tokenchars ''_.''')")
    n = 0
    for root in roots:
        for dp, dn, fn in os.walk(root):
            dn[:] = [x for x in dn if x not in (".lake", ".git", "build")]
            for f in fn:
                if f.endswith(".lean"):
                    p = os.path.join(dp, f)
                    con.executemany("INSERT INTO d VALUES (?,?,?,?,?)",
                                    [(nm, st, k, p, ln) for ln, k, nm, st in decls(p)])
        con.commit()
    n = con.execute("SELECT count(*) FROM d").fetchone()[0]
    print(n, "déclarations indexées")

def search(db, q, k=15):
    con = sqlite3.connect(db)
    for name, stmt, kind, f, ln in con.execute(
            "SELECT name, stmt, kind, file, line FROM d WHERE d MATCH ? ORDER BY rank LIMIT ?", (q, int(k))):
        print(f"{kind} {name}  [{os.path.relpath(f)}:{ln}]\n    {stmt[:240]}")

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["build"]: build(a[1], a[2:])
    elif a[:1] == ["search"]: search(a[1], a[2], *(a[3:4]))
    else: print(__doc__)
