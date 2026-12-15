"""Shared locations. Everything generated or extracted goes under work/ (git-ignored).
Override with the SHIREN3_WORK environment variable."""
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W=os.environ.get('SHIREN3_WORK') or os.path.join(ROOT,'work')
# The English-patched ISO the xdelta applies to (MD5 1c1c3e390d3c9f67223eaee7ec12b0f4)
EN_ISO=os.path.join(ROOT,'input','en_patched.iso')
# The Japanese PSP ISO (ULJS00239). Only its F4_DATA.cpk is read.
JP_ISO=os.path.join(ROOT,'input','jp.iso')
# body.dat and direntry.dat from the US Wii disc (RFSEEB), DATA partition, files/
WII_DIR=os.path.join(ROOT,'input','wii')
