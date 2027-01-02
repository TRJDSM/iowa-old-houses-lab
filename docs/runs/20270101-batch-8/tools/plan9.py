import json
_p=lambda *b:[(b[0],b[1]),(b[2],b[1]),(b[2],b[3]),(b[0],b[3])]
def own(ip): return {
 '38':[(59.2,14.8),(96.8,14.8),(96.0,98.3),(58.3,98.3),(58.3,47.4),(59.2,47.4)],
 '38m':[(30.95,1.3),(40.4,1.3),(40.4,10.3),(59.0,10.3),(59.0,12.6),(59.5,12.6),(59.5,14.7),(61.25,14.7),(61.22,47.4),(60.6,47.4),(60.6,98.3),(30.7,98.3),(30.7,47.4),(30.95,47.4)],
 '38w':[(4.7,1.3),(33.75,1.3),(33.75,47.4),(33.6,47.4),(33.6,98.3),(12,98.3),(12,98.9),(4.72,98.9),(4.72,48.2),(6.6,48.2),(6.6,45.2),(4.7,45.2)],
 '180':[(1.2,1.3),(75.5,1.3),(75.5,4.6),(91.9,4.6),(91.9,9.6),(94.1,9.6),(94.1,94.4),(78.5,94.4),(78.5,96.3),(73.5,96.3),(73.5,94.4),(63.4,94.4),(63.4,98.0),(43.5,98.0),(43.5,94.4),(37.5,94.4),(37.5,96.4),(16.5,96.4),(16.5,94.4),(1.2,94.4)],
 '170a':[(1.2,5.0),(88,5.0),(88,5.45),(95,5.45),(94.6,57.1),(24,57.1),(24,48),(1.2,48)]}
YIELD={'38m':['38'],'38w':['38m']}
TRIM={'47':['38','38m'],'37':['38w'],'190':['180'],'181':['180','190'],'153':['180','181'],'152':['180','153'],'154':['153'],'163':['153','154'],'169':['170a'],'173':['170a'],'171':['170a','173']}
GROW={'190':[_p(1.2,70,22,82.2)],
 '181':[[(8.2,7.8),(13,7.8),(13,94.8),(9.4,94.8),(9.4,12),(8.2,12)],_p(30.5,94,43.9,97.9),_p(8.9,6.6,13,9.1)],
 '153':[_p(.9,1.5,92.0,3),_p(39.5,91,78,93.55),_p(78,91,84.2,93.08),_p(84.2,91,91.6,93.17),[(90,5.6),(97.4,5.6),(97.4,16),(96.4,19.5),(90,24)]],'152':[_p(36.5,1.4,92.7,3.2)],
 '154':[_p(9.0,16.5,13,93),_p(8.0,16.5,13,45),_p(36.6,92.5,49.2,95.9)],'163':[_p(5.6,9.9,60,13.3),_p(57,11.3,96.1,13.4)],'173':[_p(2.0,5.9,9,12.5)]}
CUTS={'169':[('169',_p(33.5,91.75,100,100))],'153':[('153',_p(91.6,45,100,100))],'154':[('154',[(0,93.02),(36.6,93.02),(36.6,95.9),(49.2,95.9),(49.2,100),(0,100)])],'163':[('163',_p(0,0,100,11.5))]}
SHOTS=[('s38',['38','38m','38w'],1900),('s170',['170a'],1700),('s180',['180','153'],2000)]
LATE={}; ZOOM=[]

RUN='docs/runs/20270101-batch-8'; REP='data/controls/revised-edge-repairs-20270101h.json'; PREV='data/controls/revised-edge-repairs-20270101g.json'; DATE='2027-01-01'
MOVED=['153','180']; REISSUE=[]; FULLFRAME=[]; PIECES='data/controls/revised-display-pieces-20270101b.json'
def pieceLine(j): return '// Owner-authorized display pieces: the trimmed main frame of 65, the strip of 49 between 9th and 8th, and the two parts of 38 west of 13th, each with its own position.\nconst displayPieces='+j+';\n{const main65=sanReviewed._S.find(t=>t.u.includes(sheet65Id+"/"));if(linked65&&main65)main65.k=displayPieces.main65.k;for(const [id,name] of [["1901-0049/","west49"],["1901-0038/","mid38"],["1901-0038/","west38"]]){const s=sanReviewed._S.find(t=>t.u.includes(id));if(!s)continue;const q=new SCV([{u:s.u,c:displayPieces[name].a,k:displayPieces[name].k}])._S[0];q.pb=null;sanReviewed._S.push(q);}}\n'
META={
'38':('moderate-high','Split at 13th and 14th. Sanborn drew both streets too narrow, so everything west of 13th sat 21 to 23 ft too far east. The part from 13th to 14th now sits 22 ft farther west and the part from 14th to 15th 53 ft farther west. Nothing is stretched. East of 13th did not move.','No modern lines survive from 14th to 15th. That part rests on the printed 66 ft width of 14th and on 37, and meets 37 within about 5 ft east-west and 5 to 11 ft north-south. Street names repeat where the streets were widened.'),
'153':('moderate-high','Moved, a small turn. The old position leaned 7 to 11 ft at the north. Lot lines now average 1.5 ft off, down from 3.0, and its joins with 152, 163, 180 and 181 all closed up. Houses and stores cut off along E Walnut, E 7th and Pennsylvania are shown in full.','It meets 154 about 8 ft off north-south along the alley.'),
'180':('moderate-high','Moved about 31 ft west. The railroad tracks now run straight into 152, and the street corners it shares with 152, 181 and 190 agree within about 11 ft, where all three were 31 to 37 ft off.','Few modern lines survive. One of seven clear areas is 28 ft off. The joins with 152, 181 and 190 are the main evidence.'),
'154':(None,'Edges recut along E 7th, the alley and E Walnut. Removed the scale bar and compass that hid parts of houses, and restored the full front of 714 to 718 E Walnut. Not moved: measurements do not support a move.',''),
'163':(None,'Removed the margin that covered the fronts along the north side of E Walnut. Not moved.',''),
'170a':(None,'Edge recut along E Raccoon and S.E. 4th. The houses at the top right, hidden under the margins of 169, 171 and 173, are shown in full. Not moved.',''),
'47':(None,'Removed the bottom margin, scale bar and printed 38 that lay over 38. Not moved. 47 was right and 38 was wrong.','It averages 6 ft off.'),
'37':(None,'Right margin trimmed along 15th where the corrected 38 now sits. Not moved.',''),
'152':(None,'Top and right margins trimmed to meet 180 and 153. The printed 152 and 180 are gone. Not moved.',''),
'169':(None,'Bottom margin and scale bar that covered 170a removed. Not moved.',''),
'171':(None,'Bottom margin and printed 170 that covered 170a removed. Not moved.',''),
'173':(None,'Left edge recut along S.E. 4th so its first lot line and house numbers show. Not moved.',''),
'181':(None,'Left edge now shows the lots and house numbers along E 6th that 180 covered, and the full feed mill note on Des Moines St. Not moved.',''),
'190':(None,'Shows the house at 831 E 6th that the corner of 180 covered. Not moved.',''),
}
