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
