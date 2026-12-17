"""Locate the binary kit (cencosud-deck-kit/) that holds master.pptx, assets and fonts.
Order: env CENCOSUD_DECK_KIT -> plugin-relative kit/ -> config/settings.json "kit_paths" -> search of mounted folders.
The kit is identified by its kit.json marker, never by folder name alone."""
import glob, json, os
SKILL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def _ok(p): return p and os.path.isfile(os.path.join(p, 'kit.json'))

def find_kit():
    env = os.environ.get('CENCOSUD_DECK_KIT')
    if _ok(env): return os.path.abspath(env)
    # Installed as a plugin: kit/ sits next to skills/ (plugins/<name>/kit)
    rel = os.path.normpath(os.path.join(SKILL, '..', '..', 'kit'))
    if _ok(rel): return rel
    root = os.environ.get('CLAUDE_PLUGIN_ROOT')
    if root and _ok(os.path.join(root, 'kit')): return os.path.join(root, 'kit')
    try:
        st = json.load(open(os.path.join(SKILL, 'config', 'settings.json'), encoding='utf-8'))
    except Exception:
        st = {}
    for p in st.get('kit_paths', []):
        p = os.path.expanduser(p)
        if _ok(p): return os.path.abspath(p)
    name = st.get('kit_folder', 'cencosud-deck-kit')
    roots = st.get('search_roots', ['/sessions/*/mnt', '~', os.path.dirname(SKILL), os.getcwd()])
    for r in roots:
        r = os.path.expanduser(r)
        for depth in ('', '*/', '*/*/', '*/*/*/'):
            for hit in glob.glob(os.path.join(r, depth + name, 'kit.json')):
                return os.path.dirname(os.path.abspath(hit))
    return None

KIT = find_kit()
def require_kit():
    if not KIT:
        raise SystemExit(
            'cencosud-deck-kit not found. Connect the folder that contains "cencosud-deck-kit/" '
            '(OneDrive: UX APP Whitelabel/…/Slide Deck) or set CENCOSUD_DECK_KIT=/path/to/cencosud-deck-kit')
    return KIT

if __name__ == '__main__':
    print(KIT or 'NOT FOUND')
