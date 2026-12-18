from PIL import Image, ImageDraw, ImageFont
import os
PRJ = os.path.dirname(os.path.abspath(__file__)); os.chdir(PRJ)
ROOT = os.path.abspath(os.environ.get('VDS_ENGINE') or os.path.join(PRJ, '..', '..', 'engine'))  # the engine: video-director-skill (scripts/setup.sh puts it in ./engine)
F = os.path.join(ROOT, 'handdrawn', 'fonts') + '/'
rows=[('01.60','1 Hook','Thumb pulls the feed down; refresh spinner'),
('03.90','1 Hook','Phone is now a slot machine: lever yanks, reels land'),
('06.40','2 Skinner','Pigeon lunges at the red key (key lights up)'),
('07.90','2 Skinner','Grain drops; pigeon dips to eat'),
('11.60','3 Fixed','Every 5th peck pays: eats, then rests eyes closed'),
('17.60','3 Random','Random grain: frantic non-stop pecking, ringed'),
('22.60','4 Your feed','Pigeon shrinks to the corner, pecks on each swipe; boring posts'),
('23.90','4 Your feed','GOLD post lands and glows'),
('32.90','5 Infinite scroll','Scroll drawn, posts pop on; proud 2006 designer'),
('35.40','5 Infinite scroll','Sheet keeps growing; camera chases the bottom'),
('38.70','6 No stop','NO BOTTOM: STOP line drawn, then rubbed out'),
('41.80','6 Guilt','Tilt back up: designer turns guilty'),
('47.20','7 Try this','Steps lettered; buzzing phone, ticking alarm clock'),
('48.80','7 Try this','Clock rings and hops; phone switches off'),
('52.90','8 Tease','Red badge swells; a hand reaches for it'),
('56.40','8 End card','"Dr. Swapnil Agrawal", "Swap\'s AI World"; pigeon signs off')]
TW,TH=400,711; cols=4; pad=24; head=120; note=84
W=cols*TW+(cols+1)*pad; R=(len(rows)+cols-1)//cols; H=head+R*(TH+note+pad)+pad
sh=Image.new('RGB',(W,H),(245,246,248)); d=ImageDraw.Draw(sh)
fT=ImageFont.truetype(F+'PermanentMarker-400-normal.ttf',46); fB=ImageFont.truetype(F+'Inter-800-normal.ttf',24); fN=ImageFont.truetype(F+'Inter-500-normal.ttf',20)
d.text((pad,24),"Why You Can't Stop Scrolling - storyboard v2 (9:16, 56.5 s)",fill=(17,17,17),font=fT)
d.text((pad,84),"Swap's AI World Short #1 - full-colour whiteboard-pro redo - stills from the real renderer, captions burned - Dr. Swapnil Agrawal",fill=(255,74,28),font=fN)
for k,(t,b,n) in enumerate(rows):
    x=pad+(k%cols)*(TW+pad); y=head+(k//cols)*(TH+note+pad)
    im=Image.open(f'storyboard/sb_{t}.png').convert('RGB').resize((TW,TH),Image.LANCZOS); sh.paste(im,(x,y))
    d.rectangle((x-1,y-1,x+TW,y+TH),outline=(17,17,17),width=2)
    d.text((x,y+TH+8),f"{b}  ·  {float(t):.1f}s",fill=(255,74,28),font=fB)
    line='';ly=y+TH+40
    for w in n.split():
        if d.textlength(line+' '+w,font=fN)>TW: d.text((x,ly),line.strip(),fill=(40,40,40),font=fN); ly+=22; line=w
        else: line+=' '+w
    d.text((x,ly),line.strip(),fill=(40,40,40),font=fN)
sh.save('contact_sheet_v2.jpg',quality=88); print(sh.size)
