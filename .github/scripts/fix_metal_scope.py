"""Fix MTLBarrierScopeRenderTargets unavailability on iOS, line-based, idempotent."""
import pathlib
import sys

p = pathlib.Path(sys.argv[1])
text = p.read_text()
if '#if TARGET_OS_IOS' in text and 'MTLBarrierScopeRenderTargets' in text:
    print('already patched:', p)
    raise SystemExit(0)

lines = text.splitlines(keepends=True)
hits = [i for i, l in enumerate(lines)
        if 'if(scope&~' in l and 'MTLBarrierScopeRenderTargets' in l]
assert len(hits) == 1, f'unexpected matches: {hits}'
i = hits[0]
orig = lines[i]
indent = orig[:len(orig) - len(orig.lstrip())]
ios_line = indent + 'if(scope&~(MTLBarrierScopeBuffers|MTLBarrierScopeTextures)) {\n'
replacement = [
    indent + '#if TARGET_OS_IOS\n',
    ios_line,
    indent + '#else\n',
    orig,
    indent + '#endif\n',
]
lines[i:i + 1] = replacement
p.write_text(''.join(lines))
print('patched iOS Metal barrier scope at line', i + 1)
