# Data Install fix: the game's "Data Install" copies disc0:/PSP_GAME/INSDIR/INSDATA.CPK (PGD-encrypted,
# still the original Japanese files) to ms0:/PSP/SAVEDATA/ULJS00239DATAINSTALL/INSDATA.CPK, and when that
# file exists the game reads those files instead of the English F4_DATA.cpk (Japanese HUD labels, ally
# lines...). Fix: rename the path the game LOADS the installed data from (EBOOT string at file offset
# 0x3a6194, only used by the mount function at module 0x6070), so the open fails exactly like
# "not installed" and everything comes from F4_DATA.cpk. The installer itself (separate string copy at
# 0x3c24d0) is unchanged. Data-only change, no code or relocation touched.
SITE=0x3a6194
ORIG=b'ms0:/PSP/SAVEDATA/ULJS00239DATAINSTALL/INSDATA.CPK\x00'
NEW =b'ms0:/PSP/SAVEDATA/ULJS00239DATAINSTALL/INSDATA.ENG\x00'
def patch(d):
    d=bytearray(d); assert d[SITE:SITE+len(ORIG)]==ORIG; d[SITE:SITE+len(NEW)]=NEW; return bytes(d)

# Data Install menu + Memory Stick / sleep / save system dialog texts (UTF-8, shown by the PSP message and install dialogs).
# (file offset, original length) -> English. New text is zero-padded to the original length.
TEXTS={
 0x3832e8:(263,"Failed to load the install data.\n\nThe install data will no longer be used.\nIt will be used again automatically once it\nis read correctly from the Memory Stick™."),
 0x394768:(252,"While install data is loading, the\nMemory Stick™ access lamp flashes.\nDo not remove the Memory Stick™ or\nturn off the system during that time."),
 0x396734:(241,"Saving install data requires at least\n199 MB of free space on the Memory Stick™.\n\n*Saving a journal requires another\n896 KB or more of free space."),
 0x396828:(58,"No Memory Stick™ is inserted."),
 0x396864:(140,"An error occurred, so Data Install\nwas stopped. Try Data Install again?"),
 0x3968f4:(125,"The system entered sleep mode, so\nData Install was stopped. Try again?"),
 0x396974:(230,"There is not enough free space on the\nMemory Stick™. Installing the game data\nneeds %s or more of additional space.\nOpen the save data delete screen?"),
 0x3c28e8:(213,"There is not enough free space on the\nMemory Stick™. Creating a journal\nneeds %dKB or more of additional space.\nOpen the save data delete screen?"),
 0x3c29c0:(145,"No Memory Stick™ is inserted.\nA Memory Stick™ is needed to\ncontinue the game."),
 0x3c2a54:(162,"The Memory Stick™ was removed, so\nthe operation failed. A Memory Stick™\nis needed to continue the game."),
 0x3c2af8:(139,"Resumed from sleep mode.\nRetrying the operation that failed\nbecause of sleep mode."),
 0x3c2b84:(142,"Failed to create the journal.\nPlease insert the Memory Stick™ that\nwas inserted when the game started."),
 0x3c2c14:(296,"The game cannot continue with this save\ndata. Please insert a Memory Stick™ with\nthe correct save data.\nYou can also press the PS button (HOME\nbutton) to return to the Home Menu."),
 0x3c2d40:(167,"Online services are unavailable because\nparental controls are set on your\nPlayStation®Network account."),
 0x3965c4:(46,"This data is already installed."),
 0x3965f4:(55,"The install data is damaged."),
 0x396630:(255,"About Data Install\n\nThis English version always loads its data\nfrom the game itself, so installed data is\nnot used and does not shorten load times.\nYou do not need to install."),
 0x3c25b4:(216,"Save the install data?\n\n*Saving takes a few minutes.\n*This English version does not use\ninstall data, so installing is not needed.\n"),
 0x3c26a8:(39,"Shiren the Wanderer 3 Portable"),
 0x3c26d0:(27,"Install Data"),
 0x3c26ec:(69,"Install data for Shiren the Wanderer 3 Portable"),
}
def patch_texts(d):
    d=bytearray(d)
    for o,(n,t) in TEXTS.items():
        assert d[o+n]==0 and d[o-1]==0 and 0 not in d[o:o+n] and d[o:o+3]>=b'\xe3\x80\x80', hex(o)
        b=t.encode('utf-8'); assert t.count('%')==d[o:o+n].count(b'%'); assert len(b)<n, (hex(o),len(b),n)
        d[o:o+n]=b+b'\0'*(n-len(b))
    return bytes(d)
