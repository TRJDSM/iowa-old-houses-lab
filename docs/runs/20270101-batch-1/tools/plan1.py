def own(ip):
    b=ip('59a',37.6,'59b'); c=ip('59b',69.4,'59c')
    return {
 '60e':[(32,2.6),(70,2.6),(70,91),(32,91)],
 '59a':[(.9,1.3),(37.6,1.3),(37.6,93.7),(.9,93.7)],
 '59b':[(b-.05,1.3),(69.4,1.3),(69.4,97.5),(b-.05,97.5)],
 '59c':[(c-1,1.3),(96.8,1.3),(96.8,97.5),(c-1,97.5)],
 '57a':[(1.1,1.3),(31,1.3),(31,97.5),(1.1,97.5)],
 '152':[(2,3),(93.2,3),(93.2,95),(60,95),(54,93.6),(2,90.2)],
 '154':[(14.5,1.6),(96.8,1.6),(96.8,96.5),(6,96.5),(6,64.5),(1.2,64.5),(1.2,58)],
 '169':[(1.3,3.2),(87.3,3.2),(87.3,12.5),(90,12.5),(90,31),(87.3,31),(87.3,92.3),(33,92.3),(33,97),(1.3,97)],
 '161':[(1.3,9),(95.3,9),(95.3,88.8),(1.3,88.8)],
 '163':[(5.6,7.5),(60,7.5),(60,13.2),(96.8,13.2),(96.8,97.5),(5.6,97.5)],
 '12':[(18.4,11.6),(83,11.6),(83,92),(47,92),(47,96.2),(18.4,96.2)],
 '48':[(9.6,4.6),(9.6,42),(8.9,42),(8.9,62.5),(20.3,62.5),(19.6,72),(17,82),(17,95.6),(99,95.6),(99,5.4),(89.5,5.4),(89.5,2.6),(68.5,2.6),(68.5,4.6)],
}
YIELD={'57a':['57b',('58a',3)],'59a':['57c','58c'],'59b':['60e'],'59c':['59b'],'60e':['60w'],'161':['152'],'169':['161'],'163':['172','153'],'154':['163','182','153'],'152':['153'],'48':['39','49']}
TRIM={'162':['161','152','163'],'171':['169','161'],'11':['12'],'47':['48'],'66':['48'],'60w':['59a']}
SHOTS=[('a59',['57a','59a','59b','59c','60e'],1300),('a161',['161','152','169','171'],1500),('a163',['163','154'],1300),('a12',['12'],1200),('a48',['48','47'],1300)]
ZOOM=[('59a/60w','59a',20,92,130),('59b/60e','59b',52,85,130),('20th St','59c',70,60,110),('57a/58a','57a',18,92,110),('E 4th 161/162','161',94,55,150),('152/153 E 5th','152',93,45,130),('Walnut 153/163','163',25,13,130),('169/171','169',88,25,150),('153/154','154',5,50,150),('Vine 161/169','161',60,89,130),('12/11','12',18,60,140),('48/47','48',15,62,150)]
RUN='docs/runs/20270101-batch-1'; REP='data/controls/revised-edge-repairs-20270101a.json'; PREV='data/controls/revised-edge-repairs-20261231d.json'; DATE='2027-01-01'
MOVED=['59a','59b','59c','12','152','154','161','163']
META={
'12':('moderate-high','Corrected position. The old position stretched the sheet; it is now at Sanborn\'s own scale.','High St joins at a slight angle to 24. The Younkers note south of Walnut stands alone until sheet 7 is added.'),
'48':('moderate','First display at the original position. 47\'s wide margin is trimmed off it.','Lots along 9th St sit about 20 ft off because Sanborn drew the last half block narrow. 65\'s printed 48 and library stamp still show over Enos Ave.'),
'57a':('moderate','First display at the original position.','24th St is labelled twice. No clear check along 25th St.'),
'59a':('moderate','Corrected position. The old one stretched this strip sideways. Houses it shares with 60w now land within about 2 ft.','One of eight spots is 22 ft off, north of Clark. 21st St is labelled twice.'),
'59b':('moderate','Corrected position, at Sanborn\'s own scale.','One of seven spots is 19 ft off, north of Clark. Houses shared with 60e differ by about 5 ft. 20th and 21st St are labelled twice.'),
'59c':('moderate','Corrected position, at Sanborn\'s own scale.','20th St is labelled twice. Nothing is shown south of it yet.'),
'60e':('moderate','First display of the block from 21st to 20th only, at the original position.','The block from 20th to 19th stays hidden. Sanborn squeezed 20th St, so its houses land about 27 ft west of the same houses on 59c.'),
'152':('moderate-high','Corrected position. Hydrants and street lines on E 5th now meet 153.','One of fourteen spots is 20 ft off, by the railroad. E 5th St is labelled twice.'),
'154':('moderate','Corrected position. It now meets 153 at Pennsylvania and 163 at Walnut.','Only eight spots, none on the Capitol grounds.'),
'161':('moderate-high','Corrected position. Tracks now run into 162.','One spot near the river is 11 ft off. The riverbank has no check.'),
'163':('moderate-high','Corrected position. It was 26 ft from 162 and now meets it within about 4 ft. The white gap at Vine is closed.','No clear check east of E 8th.'),
'169':('moderate','First display at the original position. Its tracks and lot lines meet 171 within about 1 ft.','Three spots by the river along S.E. 1st are 15 to 22 ft off, perhaps because the street changed later. Two attempts to move the sheet did not improve it.'),
'11':(None,'Removed the margin and partial outlines east of 8th St that lay over 12.',''),
'47':(None,'Removed the wide blank margin east of 11th St that lay over 48, with its printed 48 and its copy of Lincoln St.',''),
'60w':(None,'Gives up the strip north of Carpenter where 60 leaves out three houses and three sheds that 59 draws.',''),
'66':(None,'Removed the bottom margin, scale bar and printed 48 that lay over houses on 48.',''),
'162':(None,'Removed the margins west of the alley and north of Walnut that lay over 161 and 152.',''),
'171':(None,'Removed the printed 171, the compass and the margin west of S.E. 3rd that lay over 169.',''),
}
