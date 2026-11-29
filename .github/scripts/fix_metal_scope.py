"""iOS Metal barrier-scope fix. No-op if upstream already uses the constexpr literal."""
import pathlib
import sys

p = pathlib.Path(sys.argv[1])
text = p.read_text()

if 'MTLBarrierScopeRenderTargets' not in text:
    print('upstream already uses constexpr literal; nothing to do')
    sys.exit(0)

if '#if TARGET_OS_IOS' in text:
    print('already patched')
    sys.exit(0)

lines = text.splitlines(keepends=True)
hits = [i for i, l in enumerate(lines)
        if 'if(scope&~' in l and 'MTLBarrierScopeRenderTargets' in l]
assert len(hits) == 1, f'unexpected matches: {hits}'

i = hits[0]
orig = lines[i]
indent = orig[:len(orig) - len(orig.lstrip())]
ios_line = indent + 'if(scope&~(MTLBarrierScopeBuffers|MTLBarrierScopeTextures)) {\n'
lines[i:i + 1] = [
    indent + '#if TARGET_OS_IOS\n',
    ios_line,
    indent + '#else\n',
    orig,
    indent + '#endif\n',
]
p.write_text(''.join(lines))
print('patched iOS Metal barrier scope at line', i + 1)
