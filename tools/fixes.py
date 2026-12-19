# -*- coding: utf-8 -*-
# Text fixes applied on top of the merged scripts. Strings are in the game's English encoding:
# ' = \xbc, ! = \xb8, ? = \xbb, page break = \x81\xa5, box end = \x81\x88\x81\xa0, continuation lines start with \r
def E(s): return s.replace("'",'\xbc').replace('!','\xb8').replace('?','\xbb').encode('latin1')
def J(s): return s.encode('cp932')
PG='\x81\xa5'
BYTE_FIXES=[(b'[so]',b'[s0]'),(b'\xb8zwA]',b'\xb8[wA]'),(b'[wA}',b'[wA]')]
NO_AUTOPAGE={'to002.fsb','to009.fsb','event_checker.fsb','sub_event_checker.fsb','test.fsb','kuon_test.fsb','chapter_select.fsb'} | {'wm%03d.fsb'%i for i in range(13)}
RUN_FIXES=[]
RUN_FIXES += [
 # Ch.7 Elder: the Wii text repeats this line twice; PSP has "you seem unwell -> page -> maybe a shot..."
 ('to012.fsb',
  [E("Village Elder: See, I knew you weren't"), E("\rfeeling well. Let me get that medicine..."),
   E("\rVillage Elder: See, I knew you weren't"), E("\rfeeling well. Let me get that medicine...")],
  [E("Village Elder: See, I knew you weren't"), E("\rfeeling well, Shiren-san.")+b'\x81\xa5',
   E("\rI'd better have the doctor give you"), E("\ra shot or something...")]),
 # PSP-only line that the Wii script doesn't have (Senki to Keima)
 ('bs022.fsb',
  [J('戦鬼「長ｲｺﾄ　ﾏﾝﾏﾄ我ﾗｦ　ﾀばｶｯﾃｸﾚﾖｳﾀﾅ'), J('\r　ケイマﾖ？')],
  [E("Battle Spirits: You've had us fooled for a"), E("\rlong time, haven't you, Keima?")]),
 # PSP-only line (Kaguya before the gate)
 ('gr025.fsb',
  [J('ｶぐﾔ姫「ｻｱ　シレン　天ﾉ門ｦ開ｹ！[wA]　ｲﾏｺｿ'), J('\r　黄泉比良坂ｶﾗ　千引ｷﾉ岩ｦ消ｼ去ﾙﾉだ！！')],
  [E("Princess Kaguya: Now, Shiren! Open the gate![wA]"), E("\rErase the boulder from Yomotsu Hirasaka!!")]),
 # PSP-only rescue tutorial line
 ('sd002.fsb',
  [J('倒ﾚﾃｼﾏｯﾀ時ﾆﾊ救助要請ｦ出ｽｺﾄﾓでｷﾙ。▼'), J('トップメニューﾉ風来救助ｶﾗ'), J('\r救助ﾉ依頼ｦ出ｼﾃ助ｹｦ待ﾄｳ。')],
  [E("If you fall, you can also call for a rescue.")+b'\x81\xa5', E("Choose Wanderer Rescue on the Top Menu,"), E("\rsend a rescue request, and wait for help.")]),
 # Wii script left this line in Japanese
 ('rd009.fsb',
  [E("More information can be found in the"), E("\rtutorials, accessible from the menu."),
   b'\r!cB\x97\xb3\x96\xac\x82\xc6\x93\xb9\x8b\xef\x90\xac\x92\xb7!r\x82\xcc\x8d\x80\x96\xda\x82\xf0\x93\xc7\x82\xe0\x82\xa4\x81B'],
  [E("For details, read !cBDragon Orbs and Item"), E("\rGrowth!r in the Tips of the menu window.")]),
]
# Village girls' handball rhyme (sung, auto-advancing, no box): 8 lines with blank spacers did not fit
# the 5-line area, so the last couplet was cut. Recast to 5 lines like the JP (one verse per line).
RUN_FIXES += [
 ('to001.fsb',
  [E("[s0][c]The[w2] prin[w2]cess ex[w2]pects[w2] a visitor[w2] in her[w2]"),
   E("\rdreams,[w2] and[w2] she[w2] waits[w2] for[w2] him[w2] to[w2] come!"), E("\r"),
   E("\rIn[w2] 100[w2] years[w2] she'll[w2] become[w2] a[w2] crane,"),
   E("\rin[w2] 300[w2] years[w2] she'll[w2] become[w2] a[w2] plum!"), E("\r"),
   E("\rIn[w2] 500[w2] years[w2] she[w2] becomes[w2] the[w2] wind,"),
   E("\rin[w2] 1,000[w2] years,[w2] what[w2] will[w2] she[w2] become?")],
  [E("[s0][c]The[w2] prin[w2]cess[w2] dreams[w2] of[w2] a[w2] visitor,[w2]"),
   E("\rand[w2] she[w2] waits[w2] for[w2] him[w2] to[w2] come!"),
   E("\rIn[w2] 100[w2] years,[w2] a[w2] crane;[w2] in[w2] 300,[w2] a[w2] plum!"),
   E("\rIn[w2] 500[w2] years[w2] she[w2] becomes[w2] the[w2] wind,"),
   E("\rin[w2] 1,000[w2] years,[w2] what[w2] will[w2] she[w2] become?")]),
]
# Text in special windows (SetWindowProperty) that did not fit (measured in game, Dec 2026):
# a window shows `lines` rows and cuts text at x+w; text starts at x+6.
# Koppa's newspaper (to002): the Wii line breaks left 5-6 short lines for a 3-4 row window.
RUN_FIXES += [
 ('to002.fsb',
  [E("After a while, we received a"), E("\rletter via the Wanderer"), E("\rInformation Service. It was"), E("\rfrom the daughter of the"), E("\rblacksmith of Otsutsuki.")],
  [E("After a while, we received a letter via the"), E("\rWanderer Information Service. It was from"), E("\rthe daughter of the blacksmith of"), E("\rOtsutsuki.")]),
 ('to002.fsb',
  [E("After a while, we received a"), E("\rletter via the Wanderer"), E("\rInformation Service. It was"), E("\rfrom the daughter of the"), E("\rblacksmith of Otsutsuki"), E("\rVillage, Sato.")],
  [E("After a while, we received a letter via the"), E("\rWanderer Information Service. It was from"), E("\rthe daughter of the blacksmith of"), E("\rOtsutsuki Village, Sato.")]),
 ('to002.fsb',
  [E("Hey! Asuka gets the good part"), E("\ragain!? No way! I demand a"), E("\rsequel! Koppa the Wanderer:"), E("\rKoppa vs. the Moon People!"), E("\rHow's that?[wA] Eh?[wA] Eh?")],
  [E("Hey! Asuka gets the good part again!?"), E("\rNo way! I demand a sequel! Koppa the"), E("\rWanderer: Koppa vs. the Moon People!"), E("\rHow's that?[wA] Eh?[wA] Eh?")]),
]
# (file, old window args, start of the window's first text line, new args) args = type,x,y,w,lines
WINDOW_FIXES = [
 ('gr002.fsb',(5,15,135,458,1),b'\xbb\xbb\xbb: \xbdShiren',(5,15,135,458,2)),
 ('gr002.fsb',(5,15,135,458,1),E('Then, the promise'),(5,15,135,458,2)),
 ('gr017.fsb',(5,15,113,450,3),E('[ms:5][s0]Princess of Karakuri'),(5,15,113,450,4)),
 ('to002.fsb',(5,22,101,435,3),E('After a while'),(5,22,101,435,4)),
 ('to013.fsb',(1,63,126,353,2),E('[s0][w0]Shiren obtained the'),(1,59,126,361,2)),
 ('to021.fsb',(1,63,126,353,2),E('[s0][w0]Shiren obtained the'),(1,59,126,361,2)),
 ('gr016.fsb',(5,90,113,375,2),E('[s0]Mr. Ogre cannot count'),(5,45,113,424,2)),
 ('gr025.fsb',(5,105,158,345,2),E('[s0]Princess of Karakuri'),(5,44,158,410,2)),
 ('gr025.fsb',(5,127,158,345,1),E('[s0]Sleeping and dreaming'),(5,68,158,408,1)),
 ('gr025.fsb',(5,127,181,345,1),E('[s0]Sleeping and dreaming'),(5,68,181,408,1)),
 ('gr029.fsb',(5,15,198,450,2),E('[s0][c][n]In the end'),(5,13,198,456,2)),
]
# gr029 save prompt (boxed window, its own wrap): keep the narrower lines of the earlier build.
RUN_FIXES += [('gr029.fsb',[E("\rYou'll lose all the current data if you choose"),E("\rnot to save here. Proceed?")],
                [E("\rYou'll lose all the current data if you"),E("\rchoose not to save here. Proceed?")])]
