"""Build the Shiren 3 Portable English fix from your own game files.

    python make.py all        extract + text + build + patch
    python make.py extract    check the input files and unpack what the build reads into work/
    python make.py text       merge the English text into the PSP scripts, ini and banner edits (work/merged/)
    python make.py build      write out/Shiren 3 Portable (English Addendum).iso and check its MD5
    python make.py patch      write the release patch out/Shiren3_EN_Addendum.xdelta (English-patched ISO -> finished ISO)
                              and check that it applies back to the exact finished ISO
    python make.py patch-jp   not released for now: out/Shiren3_Addendum.xdelta (Japanese ISO -> finished ISO,
                              includes the whole translation, ~197 MB)

Inputs (see README.md): input/en_patched.iso, input/jp.iso, input/wii/body.dat, input/wii/direntry.dat
"""
import hashlib, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(ROOT, 'tools')
sys.path.insert(0, TOOLS)
from paths import W, EN_ISO, JP_ISO, WII_DIR

OUT = os.path.join(ROOT, 'out')
OUT_ISO = os.path.join(OUT, 'Shiren 3 Portable (English Addendum).iso')
OUT_PATCH_EN = os.path.join(OUT, 'Shiren3_EN_Addendum.xdelta')  # release: from the English-patched ISO
OUT_PATCH = os.path.join(OUT, 'Shiren3_Addendum.xdelta')       # not released for now: from the Japanese ISO

# Known-good hashes. The build is deterministic: same inputs give the same ISO.
MD5 = {
    'en_iso':    '1c1c3e390d3c9f67223eaee7ec12b0f4',  # Mystery Dungeon Shiren The Wanderer 3 (English Patched).iso
    'jp_iso':    'a5a278aaea201bd6d6c5245a2bb8f220',  # the Japanese ISO the (unreleased) patch-jp target is made against
    'jp_cpk':    '198064c2da150d9bf12d615c53485a3c',  # PSP_GAME/USRDIR/F4_DATA.cpk of the JP ISO (ULJS00239)
    'body':      '735a7513c410c2e733fd23a8ec3dd637',  # US Wii (RFSEEB) DATA/files/body.dat
    'direntry':  '34a5988e49b6b81c41ac64d2d8f67a5a',  # US Wii (RFSEEB) DATA/files/direntry.dat
    'out_iso':   'd22dfb39d1a2de5a0b00db8b8b7a69fd',  # result
}
# Only these parts of the data archive are read by the build.
CPK_FILTER = ['script/', '.ini', 'gr/sys/banner/', 'gr/sys/warning.gim', 'gr/sys/top/top05.gim', 'kanji.tbl',
              'gr/gr/to001/to001.gmo', 'ms/ms_06.bin']


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 24), b''):
            h.update(b)
    return h.hexdigest()


def check(path, key, required=True):
    if not os.path.exists(path):
        sys.exit('missing: %s (see README.md, "What you need")' % os.path.relpath(path, ROOT))
    got = md5(path)
    if got == MD5[key]:
        print('  ok  ', os.path.relpath(path, ROOT))
    else:
        print('  MD5 MISMATCH', os.path.relpath(path, ROOT), got, 'expected', MD5[key])
        if required:
            sys.exit('wrong input file; the build would not match. Set SHIREN3_NOCHECK=1 to try anyway.')


def run(*args):
    print('>', ' '.join(args))
    subprocess.check_call([sys.executable] + list(args), cwd=ROOT)


def extract():
    strict = not os.environ.get('SHIREN3_NOCHECK')
    print('checking inputs')
    check(EN_ISO, 'en_iso', strict)
    check(os.path.join(WII_DIR, 'body.dat'), 'body', strict)
    check(os.path.join(WII_DIR, 'direntry.dat'), 'direntry', strict)
    if not os.path.exists(JP_ISO):
        sys.exit('missing: input/jp.iso')
    import cpkx
    for d in ('enfiles', 'en_x', 'jpfiles', 'jp_x'):
        shutil.rmtree(os.path.join(W, d), ignore_errors=True)
    run('tools/isoget.py', EN_ISO, os.path.join(W, 'enfiles'),
        'PSP_GAME/SYSDIR/EBOOT.BIN', 'PSP_GAME/USRDIR/F4_DATA.cpk')
    run('tools/isoget.py', JP_ISO, os.path.join(W, 'jpfiles'), 'PSP_GAME/USRDIR/F4_DATA.cpk')
    check(os.path.join(W, 'jpfiles', 'F4_DATA.cpk'), 'jp_cpk', strict)
    print('unpacking English data archive')
    cpkx.extract(os.path.join(W, 'enfiles', 'F4_DATA.cpk'), os.path.join(W, 'en_x'), CPK_FILTER)
    print('unpacking Japanese data archive')
    cpkx.extract(os.path.join(W, 'jpfiles', 'F4_DATA.cpk'), os.path.join(W, 'jp_x'), CPK_FILTER)
    # the JP archive is only needed for its unpacked files
    os.remove(os.path.join(W, 'jpfiles', 'F4_DATA.cpk'))


def text():
    for d in ('pspban', os.path.join('expsp', 'banner')):
        shutil.rmtree(os.path.join(W, d), ignore_errors=True)
    run('tools/pipeline.py')


def build():
    os.makedirs(OUT, exist_ok=True)
    run('tools/build.py', OUT_ISO)
    got = md5(OUT_ISO)
    if got == MD5['out_iso']:
        print('ISO matches the released build:', got)
    else:
        print('ISO MD5 is', got, '(released build is %s). Expected if you changed something.' % MD5['out_iso'])


# xdelta3 3.3.0 (https://github.com/jmacd/xdelta/releases) makes the release patch: no secondary
# compression (-S none), so every xdelta patcher (Delta Patcher, xdelta UI) can apply it,
# and with a checksum, so a wrong source ISO is rejected. Point SHIREN3_XDELTA3 at xdelta3.exe or put
# it on PATH. Without it, tools/vcdiff.py makes a larger, sector-matched patch that xdelta3 also reads.
XDELTA_ENC = ['-e', '-f', '-9', '-S', 'none', '-B', '1073741824']


def find_xdelta3():
    x = os.environ.get('SHIREN3_XDELTA3') or shutil.which('xdelta3')
    return x if x and os.path.exists(x) else None


def make_patch(src, out, label):
    x = find_xdelta3()
    test = os.path.join(W, 'patch_test.iso')
    if x:
        print('> xdelta3 encode')
        subprocess.check_call([x] + XDELTA_ENC + ['-s', src, OUT_ISO, out])
        subprocess.check_call([x, '-d', '-f', '-s', src, out, test])
    else:
        print('xdelta3 not found (set SHIREN3_XDELTA3); using tools/vcdiff.py, the patch will be larger')
        run('tools/vcdiff.py', 'encode', src, OUT_ISO, out)
        run('tools/vcdiff.py', 'decode', src, out, test)
    print('wrote', os.path.relpath(out, ROOT), os.path.getsize(out), 'bytes')
    ok = md5(test) == md5(OUT_ISO)
    os.remove(test)
    if not ok:
        sys.exit('patch round trip FAILED: %s + patch does not give the built ISO' % label)
    print('patch round trip ok: %s + patch = built ISO' % label)


def patch():
    make_patch(os.environ.get('SHIREN3_EN_ISO') or EN_ISO, OUT_PATCH_EN, 'English-patched ISO')


def patch_jp():
    check(JP_ISO, 'jp_iso', not os.environ.get('SHIREN3_NOCHECK'))
    make_patch(JP_ISO, OUT_PATCH, 'Japanese ISO')


STEPS = {'extract': extract, 'text': text, 'build': build, 'patch': patch, 'patch-jp': patch_jp}

if __name__ == '__main__':
    os.makedirs(W, exist_ok=True)
    arg = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if arg == 'all':
        for s in ('extract', 'text', 'build', 'patch'):
            STEPS[s]()
    elif arg in STEPS:
        STEPS[arg]()
    else:
        sys.exit(__doc__)
